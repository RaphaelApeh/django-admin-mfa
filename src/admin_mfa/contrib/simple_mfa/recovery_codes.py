from .models import SimpleAuthenticator


class RecoveryCodes:

    def __init__(self, auth):
        self.auth = auth

    def unusued_recovery_codes(self):
        ...

    def get_recovery_codes(self):
        ...

    def validate_code(self, code):
        ...

    @staticmethod
    def generate_codes(seed):
        ...

    def activate(self):
        ...

    def deactivate(self):
        SimpleAuthenticator.objects.filter(
            user=self.auth.user,
            type=SimpleAuthenticator.Type.RECOVERY_CODES
        ).delete()

