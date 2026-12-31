import io
import base64

from dj_rest_auth.mfa.totp import TOTP
from dj_rest_auth.mfa.recovery_codes import RecoveryCodes
from dj_rest_auth.mfa.utils import is_mfa_enabled
from dj_rest_auth.mfa.totp import build_totp_uri, generate_totp_secret
from dj_rest_auth.mfa.utils import create_totp_activation_token
from dj_rest_auth.mfa.models import Authenticator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .base import BaseBackend


class RestAuthBackend(BaseBackend):
    """MFA backend implementation backed by ``dj-rest-auth``."""

    name = "rest_auth"
    model = Authenticator

    def is_enabled(self, user, opt=None):
        """Return whether MFA is enabled for ``user``.

        Returns ``True`` for anonymous users, otherwise delegates to
        ``dj_rest_auth.mfa.utils.is_mfa_enabled``.

        :param user: Django user instance.
        :param opt: Unused parameter kept for backend interface compatibility.
        :returns: ``True`` if MFA is enabled or user is anonymous, otherwise ``False``.
        """
        if user.is_anonymous:
            return True
        return is_mfa_enabled(user)

    def get_recovery_authenticators(self, user):
        """Return the user's unused recovery codes.

        :param user: Django user instance.
        :returns: Unused recovery codes from ``RecoveryCodes.get_unused_codes``.
        """
        return RecoveryCodes.get_unused_codes(user)

    def build_totp_activation(self, request):
        """Generate a TOTP secret, provisioning URL, QR code, and activation token.

        :param request: Authenticated Django HTTP request.
        :returns: Dict containing ``secret``, ``totp_url``, ``qr_code_data_url``, and ``activation_token``.
        """
        secret = generate_totp_secret()
        totp_url = build_totp_uri(request.user, secret)
        qr_data_uri = self._generate_qr_data_uri(totp_url)
        activation_token = create_totp_activation_token(request.user, secret)
        return {
            "secret": secret,
            "totp_url": totp_url,
            "qr_code_data_url": qr_data_uri,
            "activation_token": activation_token,
        }

    @staticmethod
    def _generate_qr_data_uri(data):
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

    def totp_activate(self, user, request=None, data=None):
        """Activate TOTP and recovery codes for the user.

        :param user: Django user instance whose recovery codes are activated.
        :param request: Authenticated Django HTTP request.
        :param data: Mapping containing ``secret`` and ``code``.
        :returns: Newly activated recovery codes.
        """
        TOTP.activate(request.user, data["secret"], code=data["code"])
        return RecoveryCodes.activate(user)

    def totp_deactivate(self, user, request=None, data=None) -> None:
        """Deactivate TOTP and recovery codes for ``user``.

        :param user: Django user instance.
        :param request: Unused parameter kept for backend interface compatibility.
        :param data: Unused parameter kept for backend interface compatibility.
        """
        TOTP.deactivate(user)
        RecoveryCodes.deactivate(user)

    def regenerate_recovery_codes(self, user, request=None, data=None):
        """Validate a TOTP code and regenerate recovery codes for ``user``.

        :param user: Django user instance.
        :param request: Unused parameter kept for backend interface compatibility.
        :param data: Mapping containing a ``"code"`` entry (required).
        :raises AssertionError: If ``data`` is ``None``.
        :raises ValidationError: If the supplied TOTP code is invalid.
        :returns: Newly activated recovery codes.
        """
        assert data is not None
        code = data["code"]
        if not TOTP.validate_code(user, code):
            raise ValidationError(_("Invalid TOTP code."))
        return RecoveryCodes.activate(user)

    def get_recovery_codes(self, user, request=None, data=None):
        """Return the user's unused recovery codes.

        :param user: Django user instance.
        :param request: Unused parameter kept for backend interface compatibility.
        :param data: Unused parameter kept for backend interface compatibility.
        :returns: Unused recovery codes from ``RecoveryCodes.get_unused_codes``.
        """
        return RecoveryCodes.get_unused_codes(user)

    def verify(self, request, user, data):
        """Verify a submitted TOTP or recovery code for ``user``.

        :param request: Current Django HTTP request.
        :param user: Django user instance being verified.
        :param data: Mapping containing a ``"code"`` entry.
        :returns: ``True`` if the code is valid, otherwise ``False``.
        """
        code = data.get("code")
        if not code:
            return False
        return TOTP.validate_code(user, code) or RecoveryCodes.validate_code(user, code)
