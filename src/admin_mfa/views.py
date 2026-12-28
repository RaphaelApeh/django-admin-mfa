from django.contrib import messages
from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import FormView, TemplateView

from .backends import get_backend
from .conf import settings
from .forms import TOTPActivationForm, TOTPDeactivateForm


class BaseAdminMfaMixin(AccessMixin):
    """Base mixin for admin mfa"""

    template_name: str
    site = None  # Admin site
    view_name = None
    backend = get_backend()

    def mfa_context(self, request, **kwargs):
        extra_context = self.backend.extra_context(request)
        context = {
            "extra_context": {
                **self.site.each_context(request),
                **extra_context,
                **self.get_context_data(),
            },
            "template_name": self.template_name,
            **kwargs,
        }
        return context

    def get_backend(self):
        return self._backend

    def __init__(self, **kwargs):
        self._backend = None
        super().__init__(**kwargs)
        self._backend = get_backend()

    def dispatch(self, request, *args, **kwargs):
        assert self.site is not None
        if not self.site.has_permission(request):
            return self.handle_no_permission()
        if not self.view_name:
            return super().dispatch(request, *args, **kwargs)
        view = getattr(self.backend, self.view_name)
        return view(request, self.mfa_context(request), **kwargs)


class AdminMfaLoginView(LoginView):
    redirect_url = None

    def form_valid(self, form):
        assert self.request is not None
        user = form.get_user()
        backend = get_backend()
        if hasattr(backend, "perform_login"):
            return backend.perform_login(self.request, user, self.redirect_url)
        return super().form_valid(form)


class AdminMfaIndexView(BaseAdminMfaMixin, TemplateView):
    """Admin MFA index view"""

    template_name = settings.TEMPLATES.get("index") or "admin_mfa/index.html"


class AdminMfaActivateView(BaseAdminMfaMixin, FormView):
    template_name = settings.TEMPLATES.get("activate") or "admin_mfa/activate.html"
    form_class = TOTPActivationForm

    def dispatch(self, request, *args, **kwargs):
        if self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is already enabled."))
            return redirect("admin:mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.method == "GET":
            context.update(self.get_backend().build_totp_activation(self.request))
        return context

    def form_valid(self, form):
        backend = self.get_backend()
        request = self.request
        try:
            recovery_codes = backend.totp_activate(
                request.user, request, form.cleaned_data
            )
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)
        request.session["admin_mfa_recovery_codes"] = recovery_codes
        messages.success(request, _("MFA has been successfully activated."))
        return redirect("admin_mfa:recovery_codes")


class AdminMfaDeactivateView(BaseAdminMfaMixin, FormView):
    success_url = reverse("admin_mfa:index")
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
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)
        messages.success(request, _("MFA has been deactivated."))
        return redirect(self.success_url)


class AdminMfaAuthenticateView(BaseAdminMfaMixin, TemplateView):
    template_name = (
        settings.TEMPLATES.get("authenticate") or "admin_mfa/authenticate.html"
    )

    def dispatch(self, request, *args, **kwargs):
        return self.backend.authenticate_view(
            request, self.get_context_data(), **kwargs
        )


class AdminMfaRecoveryCodesView(BaseAdminMfaMixin, FormView):
    template_name = (
        settings.TEMPLATES.get("recovery_codes") or "admin_mfa/recovery_codes.html"
    )
    form_class = None

    def dispatch(self, request, *args, **kwargs):
        if not self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is not enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        backend, request = self.get_backend(), self.request
        codes = backend.get_recovery_codes(
            request.user, data=form.cleaned_data, request=request
        )
        request.session["admin_mfa_recovery_codes"] = codes
        return redirect("admin_mfa:recovery_codes")
