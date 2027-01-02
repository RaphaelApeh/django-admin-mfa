import io
import base64

import qrcode
import qrcode.image.svg
from django_otp import user_has_device
from django_otp.plugins.otp_totp.models import TOTPDevice
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from admin_mfa.conf import settings
from .base import BaseBackend


def build_qrcode(user, device):
    img = qrcode.make(device.config_url, image_factory=qrcode.image.svg.SvgImage)
    buf = io.BytesIO()
    img.save(buf)
    svg_b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/svg+xml;base64,{svg_b64}"


class OTPBackend(BaseBackend):
    """
    Backend for django-otp
    """

    name = "otp"
    device_model = TOTPDevice
    model = device_model
    totp_device_name = "Admin Mfa TOTP"
    recovery_device_name = "Admin Mfa Recovery Codes"

    def get_devices(self, user, confirmed=None):
        devices = self.model._default_manager.filter(user=user)
        if confirmed is not None:
            devices = devices.filter(confirmed=confirmed)
        return devices

    def get_device(self, user, device_id):
        try:
            return self.get_devices(user).get(pk=device_id)
        except (self.device_model.DoesNotExist, ValueError, TypeError):
            return None

    def is_enabled(self, user, opt=None):
        # Note: By defualt opt is confirmed
        if opt is None:
            opt = True
        assert isinstance(opt, bool)
        return user_has_device(user, confirmed=opt)

    def get_authenticators(self, user):
        return self.get_devices(user)

    def build_totp_activation(self, request):
        user = request.user
        devices = self.get_devices(user, confirmed=False)
        device = devices.first()
        if device is None:
            device = devices.create(
                user=user, name=self.totp_device_name, confirmed=False
            )
        self._device = device
        print(device)
        b64qr_url = build_qrcode(user, device)
        return {
            "qr_code_data_url": b64qr_url,
            "secret": base64.b32encode(device.bin_key).decode("utf-8"),
        }

    def totp_activate(self, user, request=None, data=None):
        if self.is_enabled(user):
            raise ValidationError(_("MFA is already activated."))
        code = data["code"]
        if hasattr(self, "_device"):
            device = self._device
        else:
            device = self.device_model.objects.filter(
                user=user, confirmed=False
            ).first()
        print(device)
        assert device is not None
        if not device.verify_token(code):
            raise ValidationError(_("Invalid code."))
        device.confirmed = True
        device.save(update_fields=("confirmed",))
        # generate recovery codes
        return self.regenerate_recovery_codes(user, request, data=None)

    def totp_deactivate(self, user, request=None, data=None) -> None:
        self.get_devices(user).delete()
        StaticDevice.objects.filter(user=user, name=self.recovery_device_name).delete()

    def get_recovery_device(self, user) -> StaticDevice | None:
        return StaticDevice.objects.filter(
            user=user, name=self.recovery_device_name
        ).first()

    def get_recovery_codes(self, user, request=None, data=None):
        if not self.is_enabled(user):
            return []
        device = self.get_recovery_device(user)
        unused_codes = [token.token for token in device.token_set.all()]
        return unused_codes

    def get_recovery_authenticators(self, user):
        # StaticDevice.verify_token() deletes the tokens when consumed,
        # So just return the tokens as it is.
        device = self.get_recovery_device(user)
        if not device:
            return []
        return device.token_set.all()

    def recovery_enabled(self, user):
        if not self.is_enabled(user):
            return False
        return self.get_recovery_device(user).token_set.count() > 0

    def regenerate_recovery_codes(self, user, request=None, data=None):
        count = settings.RECOVERY_CODES_COUNT
        assert 1 <= count <= 20, "Recovery codes count must be between 1 and 20."
        if not self.verify(request, user, data):
            raise ValidationError(_("Invalid code."))
        StaticDevice.objects.filter(user=user, name=self.recovery_device_name).delete()
        device = StaticDevice.objects.create(user=user, name=self.recovery_device_name)
        codes = [StaticToken.random_token() for _ in range(count)]
        StaticToken.objects.bulk_create(
            [StaticToken(device=device, token=code) for code in codes]
        )
        return codes

    def verify(self, request, user, data):
        code = data["code"]
        if not code:
            return False
        return self.verify_totp(user, code) or self.verify_recovery(user, code)

    def verify_totp(self, user, code):
        devices = self.get_devices(user, confirmed=True)
        for device in devices:
            if not device.verify_token(code):
                continue
            return True
        return False

    def verify_recovery(self, user, code):
        device = self.get_recovery_device(user)
        if not device:
            return False
        return device.verify_token(code)
