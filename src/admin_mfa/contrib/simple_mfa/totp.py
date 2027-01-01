import secrets

from admin_mfa.conf import settings
from .models import SimpleAuthenticator


class TOTP:

    def __init__(self, auth):
        self.auth = auth

    @staticmethod
    def generate_secret_key():
        return secrets.token_urlsafe(settings.SECRET_LENGTH)

    def validate_code(self, code):
        ...

    def activate(self, secret, code):
        ...

    def deactivate(self):
        SimpleAuthenticator.objects.filter(
            user=self.auth.user,
            type=SimpleAuthenticator.Type.TOTP
        ).delete()
