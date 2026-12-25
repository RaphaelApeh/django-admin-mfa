from allauth.account.internal.decorators import login_stage_required
from allauth.account.internal.flows.login import record_authentication
from allauth.account.utils import perform_login as allauth_perform_login
from allauth.mfa.base import views
from allauth.mfa.models import Authenticator
from allauth.mfa.recovery_codes import views as recovery_views
from allauth.mfa.stages import AuthenticateStage
from allauth.mfa.totp import views as totp_views
from allauth.mfa.utils import is_mfa_enabled
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.decorators import method_decorator

from .base import BaseBackend


class AdminMfaActivateTOTPView(totp_views.ActivateTOTPView):

    def get_success_url(self):
        if self.did_generate_recovery_codes:
            return reverse("admin:mfa_recovery_codes")
        return reverse("admin:index")


@method_decorator(
    login_stage_required(stage=AuthenticateStage.key, redirect_urlname="admin:login"),
    name="dispatch",
)
class AdminMfaAuthenticateView(views.AuthenticateView):


    def dispatch(self, request, *args, **kwargs):
        self.stage = request._login_stage  # type:ignore[attr-defined]
        if not is_mfa_enabled(
            self.stage.login.user,
            [Authenticator.Type.TOTP, Authenticator.Type.WEBAUTHN],
        ):
            return HttpResponseRedirect(reverse("admin:login"))   
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        super().form_valid(form)
        return HttpResponseRedirect(reverse("admin:index"))


class AllauthBackend(BaseBackend):

    name = "allauth"
    model = Authenticator
    index_template = "admin/mfa/backends/allauth/index.html"
    authentication_template = "admin/mfa/backends/allauth/authentication.html"
    activate_form_template = "admin/mfa/backends/allauth/activate_form.html"
    recovery_code_template = "admin/mfa/backends/allauth/recovery_codes.html"

    def is_enabled(self, user, opt=None):
        return is_mfa_enabled(user, opt)

    def _set_view(self, view_class, request, default, **kwargs):
        return view_class.as_view(**(default or {}))(request, **kwargs)

    def index_view(self, request, default=None, **kwargs):
        return self._set_view(views.IndexView, request, default, **kwargs)

    def authentication_view(self, request, default=None, **kwargs):
        return self._set_view(AdminMfaAuthenticateView, request, default, **kwargs)

    def reauthenticate_view(self, request, default=None, **kwargs):
        return self._set_view(views.ReauthenticateView, request, default, **kwargs)

    def totp_activate_view(self, request, default=None, **kwargs):
        return self._set_view(AdminMfaActivateTOTPView, request, default, **kwargs)

    def totp_deactivate_view(self, request, default=None, **kwargs):
        return self._set_view(totp_views.DeactivateTOTPView, request, default, **kwargs)

    def recovery_codes_view(self, request, default=None, **kwargs):
        return self._set_view(recovery_views.ViewRecoveryCodesView, request, default, **kwargs)

    def download_recovery_view(self, request, default=None, **kwargs):
        return self._set_view(recovery_views.DownloadRecoveryCodesView, request, default, **kwargs)

    def generate_recovery_code_view(self, request, default=None, **kwargs):
        return self._set_view(recovery_views.GenerateRecoveryCodesView, request, default, **kwargs)

    def perform_login(self, request, user, redirect_url=None):
        record_authentication(request, user, method="password") # TODO: ref url
        allauth_perform_login(request, user, redirect_url)
        redirect_url = redirect_url or reverse("admin:index")
        if self.is_enabled(user):
            redirect_url = reverse("admin:mfa_authenticate")
        return HttpResponseRedirect(redirect_url)

