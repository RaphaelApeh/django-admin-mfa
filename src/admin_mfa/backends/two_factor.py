from django_otp import user_has_device
from two_factor import views

from .base import BaseBackend


class TwoFactorBackend(BaseBackend):
    name = "two_factor"
    index_template = "admin/mfa/backends/two_factor/profile.html"
    authentication_template = ""  # TODO
    activate_form_template = "admin/mfa/backends/setup.html"
    recovery_code_template = "admin/mfa/backends/backup_tokens.html"

    def is_enabled(self, user, opt=None):
        if hasattr(user, "is_verified"):
            return user.is_verified()
        if opt is None:
            opt = True
        return user_has_device(user, confirmed=opt)

    def index_view(self, request, default=None, **kwargs):
        return self._set_view(views.ProfileView, request, default, **kwargs)

    def totp_activate_view(self, request, default=None, **kwargs):
        return self._set_view(views.SetupView, request, default, **kwargs)

    def totp_deactivate_view(self, request, default=None, **kwargs):
        return self._set_view(views.DisableView, request, default, **kwargs)

    def recovery_codes_view(self, request, default=None, **kwargs):
        return self._set_view(views.BackupTokensView, request, default, **kwargs)

    def authentication_view(self, request, default=None, **kwargs):
        return self._set_view(views.LoginView, request, default, **kwargs)
