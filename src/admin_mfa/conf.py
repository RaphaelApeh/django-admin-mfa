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
        return self._settings("ISSUER")

    @property
    def METHODS(self):
        return self._settings("METHODS", ("totp",))

    @property
    def BACKEND(self):
        return self._settings("BACKEND")

    @property
    def TEMPLATES(self):
        return self._settings("TEMPLATES", {})


settings = Settings("ADMIN_MFA")
