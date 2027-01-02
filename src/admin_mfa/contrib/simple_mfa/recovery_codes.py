import secrets

from django.core import signing

from admin_mfa.conf import settings
from .models import SimpleAuthenticator


_signing = signing.Signer(salt="admin_mfa.contrib.simple_mfa_recovery")


class RecoveryCodes:
    def __init__(self, auth):
        self.auth = auth

    def get_recovery_codes(self): ...

    def validate_code(self, code): ...

    @staticmethod
    def generate_code():
        secrets.token_urlsafe(settings.RECOVERY_CODE_COUNT)

    @staticmethod
    def _generate_code():
        return [
            RecoveryCodes.generate_code() for _ in range(settings.RECOVERY_CODES_COUNT)
        ]

    def get_unused_codes(self):
        auth = self.auth
        return auth.data.get("unused", [])

    @staticmethod
    def _sign_codes(codes):
        return [_signing.sign(code) for code in codes]

    def generate_codes(self, user):
        self.deactivate()
        codes, unused = self._generate_code(), []
        SimpleAuthenticator.objects.create(
            user=user,
            type=self.type,
            data={"codes": self._sign_codes(codes), "unused": unused},
        )
        return codes

    @classmethod
    def activate(cls, user):
        data = {"unused": [], "codes": cls._generate_code()}
        SimpleAuthenticator.objects.update_or_create(
            user=user, type=cls.type, defaults={"data": data}
        )

    def deactivate(self):
        self.model.objects.filter(user=self.auth.user, type=self.type).delete()
