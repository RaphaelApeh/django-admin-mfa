import io
import base64

from django_mfa import flows
from django_mfa.registry import registry
from django_mfa.models import Authenticator
from django_mfa.adapters.totp import TOTPAdapter
from django_mfa.adapters.recovery_codes import RecoveryCodesAdapter

from admin_mfa.backends.base import BaseBackend


class MfaBackend(BaseBackend):
    """MFA backend implementation backed by ``django-mfa``."""

    name = "django_mfa"
    model = Authenticator

    def is_enabled(self, user, opt=None):
        """Return whether MFA is enabled for ``user`` in the ``django-mfa`` registry.

        :param user: Django user instance.
        :param opt: Unused parameter kept for backend interface compatibility.
        :returns: ``True`` if enabled for ``user``, otherwise ``False``.
        """
        return registry.enabled_for(user)

    def _recovery_adapter(self):
        """Return a fresh ``RecoveryCodesAdapter`` instance."""
        return RecoveryCodesAdapter()

    def get_authenticator(self, user):
        auths = self.get_authenticators(user)
        auth = auths.filter(type=Authenticator.Type.TOTP).first()
        return auth

    def get_recovery_codes(self, user, request=None, data=None):
        """Return the user's remaining unused recovery codes.

        :param user: Django user instance.
        :param request: Unused parameter kept for backend interface compatibility.
        :param data: Unused parameter kept for backend interface compatibility.
        :returns: Remaining recovery codes from ``RecoveryCodesAdapter``.
        """
        # remain = self._recovery_adapter().remaining(user)
        qs = self.get_model().objects.filter(
            user=user, type=self.model.Type.RECOVERY_CODES
        )
        if not qs.exists():
            return []
        rc = qs.first()
        assert rc is not None
        codes = rc.data.get("used") or rc.data.get("codes")
        return codes

    def regenerate_recovery_codes(self, user, request=None, data=None):
        """Generate a new set of recovery codes for ``user``.

        :param user: Django user instance.
        :param request: Unused parameter kept for backend interface compatibility.
        :param data: Unused parameter kept for backend interface compatibility.
        :returns: Newly generated recovery codes.
        """
        return self._recovery_adapter().generate(user)

    def totp_deactivate(self, user, request=None, data=None):
        """Remove TOTP and recovery-code factors registered for ``user``.

        :param user: Django user instance.
        :param request: Unused parameter kept for backend interface compatibility.
        :param data: Unused parameter kept for backend interface compatibility.
        """
        authenticators = self.get_authenticators(user).filter(
            user=user, type__in=[self.model.Type.TOTP, self.model.Type.RECOVERY_CODES]
        )
        [flows.remove_factor(auth) for auth in authenticators]

    @staticmethod
    def _generate_qr_data_uri(data: str):
        """Encode ``data`` as a base64 SVG QR-code data URI.

        :param data: Provisioning URI or text payload to encode.
        :returns: ``data:image/svg+xml;base64,...`` URI string.
        """
        import qrcode
        import qrcode.image.svg

        img = qrcode.make(data, image_factory=qrcode.image.svg.SvgImage)
        buf = io.BytesIO()
        img.save(buf)
        svg_b64 = base64.b64encode(buf.getvalue()).decode()
        return f"data:image/svg+xml;base64,{svg_b64}"

    def build_totp_activation(self, request):
        """Begin TOTP enrollment and return the secret and QR-code data URI.

        :param request: Authenticated Django HTTP request.
        :returns: Dict containing ``secret`` and ``qr_code_data_url``.
        """
        data = TOTPAdapter().begin_enroll(request)
        raw_uri = data["provisioning_uri"]
        qr_data_uri = self._generate_qr_data_uri(raw_uri)
        return {
            "secret": data["secret_key"],
            "qr_code_data_url": qr_data_uri,
        }

    def totp_activate(self, user, request=None, data=None):
        """Complete TOTP enrollment and generate recovery codes for ``user``.

        :param user: Django user instance to enroll.
        :param request: Django HTTP request (required).
        :param data: Mapping containing ``secret`` and ``code`` (required).
        :raises AssertionError: If ``request`` or ``data`` is missing/empty.
        :returns: Newly generated recovery codes.
        """
        assert all((request, data))
        data.update({"secret_key": data["secret"]})
        TOTPAdapter().complete_enroll(request, data)
        return self._recovery_adapter().generate(user)

    def verify(self, request, user, data):
        if data is None:
            return False
        return self.verify_totp(request, user, data) or self.verify_recovery(
            request, user, data
        )

    def verify_totp(self, request, user, data) -> bool:
        auth = self.get_authenticator(user)
        if not auth:
            return False
        data.update({"secret": auth.data["secret"]})
        # TODO: not sure -> data.update(auth.data)
        return TOTPAdapter().complete_verify(request, user, data)

    def verify_recovery(self, request, user, data):
        if not data.get("code"):
            return False
        return self._recovery_adapter().complete_verify(request, user, data)
