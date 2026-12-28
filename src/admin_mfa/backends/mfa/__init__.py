from django_mfa.registry import registry

from admin_mfa.backends.base import BaseBackend

from . import views


class MfaBackend(BaseBackend):
    index_template = "admin_mfa/mfa/manage.html"
    recovery_code_template = "admin_mfa/mfa/recovery_codes.html"

    def is_enabled(self, user, opt=None):
        return registry.enabled_for(user)

    def index_view(self, request, default=None, **kwargs):
        return self._set_view(views.SecuritySettings, request, default, **kwargs)

    def recovery_codes_view(self, request, default=None, **kwargs):
        return self._set_view(views.RecoveryCodesView, request, default, **kwargs)

    def totp_activate_view(self, request, default=None, **kwargs):
        pass

    def totp_deactivate_view(self, request, default=None, **kwargs):
        pass
