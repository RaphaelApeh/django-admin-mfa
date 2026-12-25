from two_factor import views

from .base  import BaseBackend


class TwoFactorBackend(BaseBackend):

    name = "two_factor"
    index_template = None
    authentication_template = None
    activate_form_template = None
    recovery_code_template = None


    def is_enabled(self, user, opt=None):
        pass

    def index_view(self, request, default=None, **kwargs):
        return self._set_view(views.ProfileView, request, default, **kwargs)

    def totp_activate_view(self, request, default=None, **kwargs):
        return self._set_view(views.SetupView, request, default, **kwargs)

    def totp_deactivate_view(self, request, default=None, **kwargs):
        return self._set_view(views.DisableView, request, default, **kwargs)

    def generate_recovery_code_view(self, request, default=None, **kwargs):
        return self._set_view(views.BackupTokensView, request, default, **kwargs)

