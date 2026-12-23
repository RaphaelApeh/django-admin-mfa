from allauth.mfa.base import views
from allauth.mfa.models import Authenticator
from allauth.mfa.utils import is_mfa_enabled
from allauth.mfa.recovery_codes import views as recovery_views
from allauth.mfa.totp import views as totp_views

from .base import BaseBackend


class AllauthBackend(BaseBackend):

    name = "allauth"
    model = Authenticator
    index_template = "admin/mfa/backends/allauth/index.html"
    authentication_template = "admin/mfa/backends/allauth/authentication.html"

    def is_enabled(self, user, opt=None):
        return is_mfa_enabled(user, opt)

    def _set_view(self, view_class, request, default, **kwargs):
        return view_class.as_view(**(default or {}))(request, **kwargs)

    def index_view(self, request, default=None, **kwargs):
        return self._set_view(views.IndexView, request, default, **kwargs)

    def authentication_view(self, request, default=None, **kwargs):        
        return self._set_view(views.AuthenticateView, request, default, **kwargs)

    def totp_activate_view(self, request, default=None, **kwargs):
        return self._set_view(totp_views.ActivateTOTPView, request, default, **kwargs)

    def totp_deactivate_view(self, request, default=None, **kwargs):
        return self._set_view(totp_views.DeactivateTOTPView, request, default, **kwargs)

    def download_recovery_views(self, request, default=None, **kwargs):
        return self._set_view(recovery_views.DownloadRecoveryCodesView, request, default, **kwargs)

    def generate_recovery_code_view(self, request, default=None, **kwargs):
        return self._set_view(recovery_views.GenerateRecoveryCodesView, request, default, **kwargs)
