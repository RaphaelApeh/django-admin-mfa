import secrets

import pyotp
from django.core import signing
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from admin_mfa.conf import settings
from .models import SimpleAuthenticator


_signing = signing.Signer(salt="admin_mfa.contrib.simple_mfa_totp")


class TOTP:
    type = SimpleAuthenticator.Type.TOTP

    def __init__(self, auth):
        self.auth = auth

    @staticmethod
    def generate_secret_key():
        return secrets.token_urlsafe(settings.SECRET_LENGTH)

    @staticmethod
    def setup(user):
        secret = TOTP.generate_secret_key()
        issuer = settings.ISSUER
        totp = pyotp.TOTP(secret, issuer=issuer)
        name = getattr(user, "email", "") or user.get_username()
        url = totp.provisioning_uri(name, issuer_name=issuer)
        return {"url": url, "secret": secret}

    @staticmethod
    def _verify_code(secret, code):
        return pyotp.TOTP(secret).verify(code, valid_window=1)

    def validate_code(self, code):
        auth = self.auth
        signed_secret = auth.data.get("secret")
        if not all((signed_secret, code)):
            return False
        try:
            secret = _signing.unsign(signed_secret)
        except signing.BadSignature:
            return False
        if not self._verify_code(secret, code):
            return False
        auth.last_used_at = timezone.now()
        auth.save()
        return True

    @classmethod
    def activate(cls, user, secret, code):
        data = {"secret": _signing.sign(secret)}
        if not cls._verify_code(secret, code):
            raise ValidationError(_("Invalid code"))
        with transaction.atomic():
            auth, _ = SimpleAuthenticator.objects.update_or_create(
                user=user, type=cls.type, default={"data": data}
            )
        return auth

    def deactivate(self):
        SimpleAuthenticator.objects.filter(
            user=self.auth.user, type=SimpleAuthenticator.Type.TOTP
        ).delete()
