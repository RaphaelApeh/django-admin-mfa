Implementing a Custom Backend
------------------------

A backend connects the admin's MFA views to the code that stores and checks
authenticators. To write one:

1. Provide an authenticator model.
2. Subclass :py:class:`BaseBackend`.
3. Implement the six abstract methods.
4. Override the shared helpers where your provider needs it.
5. Register the backend in your settings.

The example below uses `pyotp <https://pypi.org/project/pyotp/>`_ and stores
everything in your own database.

.. code-block:: console

    $ pip install pyotp

1. Create the model
~~~~~~~~~~~~~~~~~~~

The shared helpers rely on the ``user``, ``type`` and ``created_at`` fields,
and on ``Type.RECOVERY_CODES``.

.. code-block:: python

    # myapp/models.py
    from django.conf import settings
    from django.db import models


    class Authenticator(models.Model):
        class Type(models.TextChoices):
            TOTP = "totp", "TOTP"
            RECOVERY_CODES = "recovery_codes", "Recovery codes"

        user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
        type = models.CharField(max_length=20, choices=Type.choices)
        data = models.JSONField(default=dict)
        created_at = models.DateTimeField(auto_now_add=True)

        class Meta:
            constraints = [
                models.UniqueConstraint(
                    fields=["user", "type"], name="unique_authenticator_type"
                )
            ]

Then run ``makemigrations`` and ``migrate``.

2. Write the backend
~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

    # myapp/backends.py
    import secrets
    import time

    import pyotp
    from django.core.exceptions import ValidationError
    from django.db import transaction
    from django.utils.crypto import constant_time_compare

    from admin_mfa.backends.base import BaseBackend

    from .models import Authenticator


    class TOTPBackend(BaseBackend):
        model = Authenticator
        name = "totp"

        def is_enabled(self, user, opt=None):
            kind = opt or self.model.Type.TOTP
            return self.get_authenticators(user).filter(type=kind).exists()

        def totp_activate(self, user, request=None, data=None):
            data = data or {}
            secret = data.get("secret")
            counter = self._match(secret, data.get("code", "")) if secret else None
            if counter is None:
                raise ValidationError("Invalid code.")
            with transaction.atomic():
                self.model.objects.update_or_create(
                    user=user,
                    type=self.model.Type.TOTP,
                    defaults={"data": {"secret": secret, "last_counter": counter}},
                )
                return self.regenerate_recovery_codes(user)

        def totp_deactivate(self, user, request=None, data=None):
            self.get_authenticators(user).delete()

        def get_recovery_authenticators(self, user):
            return self.get_authenticators(user).filter(
                type=self.model.Type.RECOVERY_CODES
            )

        def recovery_enabled(self, user):
            return self.get_recovery_authenticators(user).exists()

        def get_recovery_codes(self, user, request=None, data=None):
            row = self.get_recovery_authenticators(user).first()
            return row.data["codes"] if row else []

        def regenerate_recovery_codes(self, user, request=None, data=None):
            codes = [secrets.token_hex(5) for _ in range(10)]
            self.model.objects.update_or_create(
                user=user,
                type=self.model.Type.RECOVERY_CODES,
                defaults={"data": {"codes": codes}},
            )
            return codes

        def verify(self, request, user, data):
            code = str(data.get("code", "")).strip()
            with transaction.atomic():
                rows = {
                    row.type: row
                    for row in self.get_authenticators(user).select_for_update()
                }
                totp = rows.get(self.model.Type.TOTP)
                if totp is None:
                    return False

                counter = self._match(
                    totp.data["secret"], code, after=totp.data["last_counter"]
                )
                if counter is not None:
                    totp.data["last_counter"] = counter
                    totp.save(update_fields=["data"])
                    return True

                recovery = rows.get(self.model.Type.RECOVERY_CODES)
                if recovery and code in recovery.data["codes"]:
                    recovery.data["codes"].remove(code)
                    recovery.save(update_fields=["data"])
                    return True
            return False

        def _match(self, secret, code, after=-1):
            """Return the matching 30-second time step, or None."""
            totp = pyotp.TOTP(secret)
            now = int(time.time())
            for drift in (-30, 0, 30):
                moment = now + drift
                counter = moment // 30
                if counter > after and constant_time_compare(totp.at(moment), code):
                    return counter
            return None

3. Register the backend
~~~~~~~~~~~~~~~~~~~~~~~

Point ``ADMIN_MFA["BACKEND"]`` to your class by its dotted path.

.. code-block:: python

    # settings.py
    ADMIN_MFA = {
        "BACKEND": "myapp.backends.TOTPBackend",
    }

4. Enroll a user
~~~~~~~~~~~~~~~~

Generate the secret on the server, keep it in the session, and show it to the
user as a QR code made from the provisioning URI.

.. code-block:: python

    secret = pyotp.random_base32()
    request.session["totp_secret"] = secret
    uri = pyotp.TOTP(secret).provisioning_uri(
        name=request.user.get_username(), issuer_name="Django admin"
    )

When the user submits their first code:

.. code-block:: python

    codes = TOTPBackend(request).totp_activate(
        request.user,
        data={
            "secret": request.session["totp_secret"],
            "code": request.POST["code"],
        },
    )

5. Test it
~~~~~~~~~~

.. code-block:: python

    import pyotp
    from django.contrib.auth import get_user_model
    from django.test import TestCase

    from myapp.backends import TOTPBackend


    class TOTPBackendTests(TestCase):
        def setUp(self):
            self.user = get_user_model().objects.create_user("alice", password="pw")
            self.backend = TOTPBackend()
            secret = pyotp.random_base32()
            self.code = pyotp.TOTP(secret).now()
            self.codes = self.backend.totp_activate(
                self.user, data={"secret": secret, "code": self.code}
            )

        def test_totp_code_cannot_be_replayed(self):
            data = {"code": self.code}
            self.assertFalse(self.backend.verify(None, self.user, data))

        def test_recovery_code_works_once(self):
            data = {"code": self.codes[0]}
            self.assertTrue(self.backend.verify(None, self.user, data))
            self.assertFalse(self.backend.verify(None, self.user, data))

    .. note::
       
        Before production encrypt secrets and recovery codes at rest. The example stores them as plain text to stay short.
