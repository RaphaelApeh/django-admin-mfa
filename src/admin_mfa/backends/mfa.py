import io
import base64

from django_mfa import flows
from django_mfa.registry import registry
from django_mfa.models import Authenticator
from django_mfa.adapters.totp import TOTPAdapter
from django_mfa.adapters.recovery_codes import RecoveryCodesAdapter

from admin_mfa.backends.base import BaseBackend


class MfaBackend(BaseBackend):
    """Django MFA Backend"""

    name = "mfa"
    model = Authenticator

    def is_enabled(self, user, opt=None):
        return registry.enabled_for(user)

    def _recovery_adapter(self):
        return RecoveryCodesAdapter()

    def get_authenticator(self, user):
        auths = self.get_authenticators(user)
        auth = auths.filter(type=Authenticator.Type.TOTP).first()
        return auth

    def get_recovery_codes(self, user, request=None, data=None):
        return self._recovery_adapter().remaining(user)

    def regenerate_recovery_codes(self, user, request=None, data=None):
        return self._recovery_adapter().generate(user)

    def totp_deactivate(self, user, request=None, data=None):
        authenticators = self.get_authenticators(user).filter(
            user=user, type__in=[self.model.Type.TOTP, self.model.Type.RECOVERY_CODES]
        )
        [flows.remove_factor(auth) for auth in authenticators]

    @staticmethod
    def _generate_qr_data_uri(data: str):
        import qrcode
        import qrcode.image.svg

        img = qrcode.make(data, image_factory=qrcode.image.svg.SvgImage)
        buf = io.BytesIO()
        img.save(buf)
        svg_b64 = base64.b64encode(buf.getvalue()).decode()
        return f"data:image/svg+xml;base64,{svg_b64}"

    def build_totp_activation(self, request):
        data = TOTPAdapter().begin_enroll(request)
        raw_uri = data["provisioning_uri"]
        qr_data_uri = self._generate_qr_data_uri(raw_uri)
        return {
            "secret": data["secret"],
            "qr_code_data_url": qr_data_uri,
        }

    def totp_activate(self, user, request=None, data=None):
        assert all((request, data))
        """
        NOTE:
            complete_enroll() accept secret and code.
        """
        TOTPAdapter().complete_enroll(request, data)
        return self._recovery_adapter().generate(user)

    def verify(self, request, user, data):
        if data is None:
            return False
        return self.verify_totp(request, user, data) or \
               self.verify_recovery(request, user, data)

    def verify_totp(self, request, user, data) -> bool:
        auth = self.get_authenticator(user)
        if not auth:
            return False
        data.update({
            "secret": auth.data["secret"]
        })
        # TODO: not sure -> data.update(auth.data) 
        return TOTPAdapter().complete_verify(request, user, data)

    def verify_recovery(self, request, user, data):
        if not data.get("code"):
            return False
        return self._recovery_adapter().complete_verify(request, user, data)
