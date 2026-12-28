import base64
import io

from dj_rest_auth.mfa.recovery_codes import RecoveryCodes
from dj_rest_auth.mfa.totp import TOTP, build_totp_uri, generate_totp_secret
from dj_rest_auth.mfa.utils import create_totp_activation_token, is_mfa_enabled

from .base import BaseBackend


class RestAuthBackend(BaseBackend):
    def is_enabled(self, user, opt=None):
        if user.is_anonymous:
            return True
        return is_mfa_enabled(user)

    def build_totp_activation(self, request):
        secret = generate_totp_secret()
        totp_url = build_totp_uri(request.user, secret)
        qr_data_uri = self._generate_qr_data_uri(totp_url)
        activation_token = create_totp_activation_token(request.user, secret)
        return {
            "secret": secret,
            "totp_url": totp_url,
            "qr_code_data_uri": qr_data_uri,
            "activation_token": activation_token,
        }

    @staticmethod
    def _generate_qr_data_uri(data):
        import qrcode
        import qrcode.image.svg

        img = qrcode.make(data, image_factory=qrcode.image.svg.SvgImage)
        buf = io.BytesIO()
        img.save(buf)
        svg_b64 = base64.b64encode(buf.getvalue()).decode()
        return f"data:image/svg+xml;base64,{svg_b64}"

    def totp_activate(self, user, request=None, data=None):
        TOTP.activate(request.user, data["secret"], code=data["code"])
        return RecoveryCodes.activate(user)

    def totp_deactivate(self, user, request=None, data=None) -> None:
        TOTP.deactivate(user)
        RecoveryCodes.deactivate(user)

    def regenerate_recovery_codes(self, user, request=None, data=None):
        return RecoveryCodes.activate(user)

    def get_recovery_codes(self, user, request=None, data=None):
        return RecoveryCodes.get_unused_codes(user)
