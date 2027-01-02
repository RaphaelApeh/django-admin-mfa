from django.conf import settings as django_settings


class Settings:
    def __init__(self, name):
        assert name is not None
        self.name = name

    def _settings(self, key, default=None):
        return getattr(django_settings, self.name, {}).get(key, default)

    def __getattr__(self, name):
        return getattr(django_settings, name)

    @property
    def REQUIRED(self):
        return self._settings("REQUIRED", True)

    @property
    def ISSUER(self):
        """
        for simple-mfa
        """
        return self._settings("ISSUER")

    @property
    def METHODS(self):
        return self._settings("METHODS", ("totp", "recovery_codes"))

    @property
    def BACKEND(self):
        return self._settings("BACKEND")

    @property
    def TEMPLATES(self):
        return self._settings("TEMPLATES", {})

    @property
    def SECRET_LENGTH(self):
        return self._settings("SECRET_LENGTH", 10)

    @property
    def ADMIN_SITE(self):
        return self._settings("ADMIN_SITE", None)

    @property
    def RECOVERY_CODES_COUNT(self):
        return self._settings("RECOVERY_CODES_COUNT", 10)

    @property
    def RECOVERY_CODE_COUNT(self):
        return self._settings("RECOVERY_CODE_COUNT", 9)

    @property
    def REAUTH_MANDATORY(self):
        return self._settings("REAUTH_MANDATORY", True)


settings = Settings("ADMIN_MFA")
