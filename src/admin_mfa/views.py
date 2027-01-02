from django.contrib import messages, admin, auth
from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import LoginView
from django.contrib.sites.shortcuts import get_current_site
from django.shortcuts import redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView, FormView, View
from django.views.decorators.debug import sensitive_post_parameters
from django.contrib.auth import REDIRECT_FIELD_NAME, get_user_model
from django.utils.decorators import method_decorator
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse, Http404
from django.core.exceptions import ValidationError, PermissionDenied

from .forms import (
    TOTPActivationForm,
    TOTPDeactivateForm,
    RecoveryCodesForm,
    MfaAuthenticateForm,
    ReauthenticateForm,
)
from .decorators import reauthenticate_required, _REAUTH_KEY
from .backends import get_backend
from .conf import settings


UserModel = get_user_model()

_USER_SESSION_KEY = "_admin_mfa_user"

_ADMIN_MFA_RECOVERY_CODES = "_admin_mfa_recovery_codes"


class AdminSiteMixin:
    def __init__(self, **kwargs):
        self._backend = None
        super().__init__(**kwargs)
        self.backend = self._backend = (
            get_backend() if self._backend is None else self._backend
        )
        if self.site is None:
            self.site = settings.ADMIN_SITE or admin.site


class BaseAdminMfaMixin(AdminSiteMixin, AccessMixin):
    """Base mixin for admin MFA"""

    template_name: str
    site = None  # Admin site

    def mfa_context(self, request, **kwargs):
        extra_context = self.backend.extra_context(request)
        current_site = get_current_site(request)
        context = {
            **self.site.each_context(request),
            **extra_context,
            "MFA_SUPPORTED_TYPES": settings.METHODS,
            "is_mfa_enabled": self.get_backend().is_enabled(request.user),
            "mfa_backend": self.get_backend(),
            "site": current_site,
            "site_name": current_site.name,
            **kwargs,
        }
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.mfa_context(self.request))
        return context

    def get_backend(self):
        return self._backend

    def dispatch(self, request, *args, **kwargs):
        assert self.site is not None
        if not self.site.has_permission(request):
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)


class AdminMfaRequired(BaseAdminMfaMixin):
    def dispatch(self, request, *args, **kwargs):
        if not self.backend.is_enabled(request.user):
            messages.warning(request, _("MFa is not enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)


class AdminMfaLoginView(AdminSiteMixin, LoginView):
    """
    Admin MFA login view.
    """

    site = None

    def form_valid(self, form):
        request = self.request
        user = form.get_user()
        backend = get_backend()
        if not backend.is_enabled(user):
            return super().form_valid(form)
        request.session[_USER_SESSION_KEY] = user.pk
        return redirect("admin_mfa:authenticate")


class AdminMfaIndexView(BaseAdminMfaMixin, TemplateView):
    """Admin MFA index view"""

    template_name = settings.TEMPLATES.get("index") or "admin_mfa/index.html"


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
@method_decorator(reauthenticate_required(required=True), name="dispatch")
class AdminMfaActivateView(BaseAdminMfaMixin, FormView):
    template_name = settings.TEMPLATES.get("activate") or "admin_mfa/activate.html"
    form_class = TOTPActivationForm

    def dispatch(self, request, *args, **kwargs):
        if self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is already enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.method == "GET":
            context.update(self.get_backend().build_totp_activation(self.request))
        return context

    def form_valid(self, form):
        backend = self.get_backend()
        request = self.request
        data = request.POST.dict()
        data.update(form.cleaned_data)
        try:
            recovery_codes = backend.totp_activate(request.user, request, data)
        except ValidationError as e:
            form.add_error(None, str(e.messages[0]))
            return self.form_invalid(form)
        request.session.pop(_REAUTH_KEY, None)
        request.session[_ADMIN_MFA_RECOVERY_CODES] = recovery_codes
        messages.success(request, _("MFA has been successfully activated."))
        return redirect("admin_mfa:recovery_codes")


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
@method_decorator(reauthenticate_required, name="dispatch")
class AdminMfaDeactivateView(BaseAdminMfaMixin, FormView):
    success_url = reverse_lazy("admin_mfa:index")
    template_name = settings.TEMPLATES.get("deactivate") or "admin_mfa/deactivate.html"
    form_class = TOTPDeactivateForm

    def dispatch(self, request, *args, **kwargs):
        if not self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is not enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        backend, request = self.get_backend(), self.request
        try:
            backend.totp_deactivate(request.user, request, form.cleaned_data)
        except ValidationError as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)
        request.session.pop(_REAUTH_KEY, None)
        messages.success(request, _("MFA has been deactivated."))
        return redirect(self.success_url)


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
class AdminMfaAuthenticateView(AdminSiteMixin, FormView):
    template_name = (
        settings.TEMPLATES.get("authenticate") or "admin_mfa/authenticate.html"
    )
    form_class = MfaAuthenticateForm
    site = None
    user_pk_field_name = "pk"

    def __init__(self, **kwargs):
        self._user = None
        super().__init__(**kwargs)

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.warning(request, _("User is already authenticated."))
            return redirect("admin_mfa:index")

        user_pk = request.session.get(_USER_SESSION_KEY, None)
        if user_pk is None:
            raise PermissionDenied
        try:
            self.user_pk = UserModel._meta.pk.to_python(user_pk)
        except ValidationError as err:
            raise ValueError(err.messages[0])
        return super().dispatch(request, *args, **kwargs)

    def get_user(self):
        if self._user is not None:
            return self._user
        self._user = user = UserModel.objects.get(pk=self.user_pk)
        return user

    def form_valid(self, form):
        site = self.site
        request = self.request
        try:
            user = self.get_user()
        except UserModel.DoesNotExist:
            form.add_error(None, _("User does not exists."))
            return self.form_invalid(form)
        assert user is not None
        backend = get_backend()
        data = form.cleaned_data
        if not backend.verify(request, user, data):
            form.add_error("code", _("Invalid Code."))
            return self.form_invalid(form)
        # Login
        request.session.pop(_USER_SESSION_KEY)
        auth.login(request, user)
        return redirect(reverse("admin:index", current_app=site.name))


@method_decorator(sensitive_post_parameters("password"), name="dispatch")
class AdminMfaReauthenticateView(AdminSiteMixin, FormView):
    template_name = (
        settings.TEMPLATES.get("reauthenticate") or "admin_mfa/reauthenticate.html"
    )
    site = None
    form_class = ReauthenticateForm

    def dispatch(self, request, *args, **kwargs):
        next_url = self.next_url = request.GET.get(REDIRECT_FIELD_NAME)
        if next_url and not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        kwargs["next_url"] = self.next_url
        kwargs["next"] = REDIRECT_FIELD_NAME
        return super().get_context_data(**kwargs)

    def form_valid(self, form):
        data = form.cleaned_data
        request = self.request
        if next_url := request.POST.get(REDIRECT_FIELD_NAME):
            self.next_url = next_url
        password = data.get("password")
        user = request.user
        if not user.check_password(password):
            form.add_error("password", _("Invalid password."))
            return self.form_invalid(form)
        request.session[_REAUTH_KEY] = True
        messages.success(request, _("Re-Authenticated Successfully."))
        return redirect(self.next_url)


class AdminMfaRecoveryCodesView(AdminMfaRequired, TemplateView):
    template_name = (
        settings.TEMPLATES.get("recovery_codes") or "admin_mfa/recovery_codes.html"
    )

    def dispatch(self, request, *args, **kwargs):
        if not self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is not enabled."))
            return redirect("admin_mfa:index")
        if _ADMIN_MFA_RECOVERY_CODES in request.session:
            messages.warning(
                request, _("Recovery codes are only going to be display once.")
            )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        unused_codes = self.request.session.pop(_ADMIN_MFA_RECOVERY_CODES, [])
        print(self.backend.get_recovery_codes(self.request.user, self.request))
        if not unused_codes:
            unused_codes = ["******" for _ in range(10)]  # TODO: NOT SURE
        kwargs["unused_codes"] = unused_codes
        return super().get_context_data(**kwargs)


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
@method_decorator(reauthenticate_required, name="dispatch")
class AdminMfaRecoveryCodesGenView(AdminMfaRequired, FormView):
    template_name = (
        settings.TEMPLATES.get("recovery_code_gen")
        or "admin_mfa/recovery_code_gen.html"
    )
    form_class = RecoveryCodesForm

    def form_valid(self, form):
        backend, request = self.get_backend(), self.request
        try:
            codes = backend.regenerate_recovery_codes(
                request.user, data=form.cleaned_data, request=request
            )
        except ValidationError as err:
            form.add_error("code", err.messages[0])
            return self.form_invalid(form)
        request.session.pop(_REAUTH_KEY, None)
        request.session[_ADMIN_MFA_RECOVERY_CODES] = codes
        return redirect("admin_mfa:recovery_codes")


class AdminMfaDownloadRecoveryView(AdminMfaRequired, View):
    """Download Admin user recovery codes"""

    def get(self, request):
        backend = self.backend
        if not backend.is_enabled(request.user):
            raise Http404
        codes = backend.get_recovery_codes(request.user, request)
        content = "\n".join(codes)
        response = HttpResponse(content)
        response["Content-Disposition"] = 'attachment; filename="recovery-codes.txt"'
        return response
