from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render, resolve_url
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView, View
from django_mfa import events, flows, policy
from django_mfa.adapters.recovery_codes import RecoveryCodesAdapter
from django_mfa.conf import settings as mfa_settings
from django_mfa.decorators import mfa_recent_required
from django_mfa.models import Authenticator
from django_mfa.registry import registry
from django_mfa.views.verify import GENERIC_ERROR, _adapter_or_404


class MfaContextMixin:
    base_template = mfa_settings.MFA_BASE_TEMPLATE

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["base_template"] = self.base_template
        return context


@method_decorator(login_required, name="dispatch")
class SecuritySettings(MfaContextMixin, TemplateView):
    template_name: str

    def get_context_data(self, **kwargs):
        request = self.request
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "enabled_adapters": registry.enabled_for(request.user),
                "available_adapters": registry.available_for(request.user),
                "authenticators": Authenticator.objects.filter(
                    user=request.user
                ).order_by("type", "created_at"),
                "recovery_codes_remaining": RecoveryCodesAdapter().remaining(
                    request.user
                ),
                "owned_by_enterprise": mfa_settings.MFA_OWNED_BY_ENTERPRISE,
                "base_template": mfa_settings.MFA_BASE_TEMPLATE,
                "mfa_enrollment_required": self.enrollment_required(request.user),
                "grace": policy.grace_state(request.user),
            }
        )
        return context

    def enrollment_required(self, user):
        return bool(
            policy.resolve()
            and not registry.has_primary_factor(user)
            and policy.mfa_required_for(user)
        )


@method_decorator(
    [login_required, mfa_recent_required(allow_unenrolled=True)], name="dispatch"
)
class RecoveryCodesView(MfaContextMixin, TemplateView):
    template_name: str
    next_url = settings.LOGIN_REDIRECT_URL

    def get_context_data(self, **kwargs):
        request = self.request
        context = super().get_context_data(**kwargs)
        has_codes = Authenticator.objects.filter(
            user=request.user, type=Authenticator.Type.RECOVERY_CODES
        ).exists()
        codes = None
        if not has_codes:
            codes = RecoveryCodesAdapter().generate(request.user)
            events.factor_added.send_robust(
                sender=RecoveryCodesAdapter,
                user=request.user,
                authenticator=Authenticator.objects.get(
                    user=request.user, type=Authenticator.Type.RECOVERY_CODES
                ),
                request=request,
            )
        next_url = resolve_url(self.next_url)
        context["codes"] = codes
        context["next_url"] = next_url
        return context


@method_decorator(
    [login_required, mfa_recent_required(allow_unenrolled=True)], name="dispatch"
)
class ManageFactors(MfaContextMixin, View):
    redirect_url = None
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        try:
            authenticator = get_object_or_404(
                Authenticator, pk=int(request.POST.get("pk", "")), user=request.user
            )
        except (TypeError, ValueError, OverflowError):
            # ValueError/TypeError: int() rejects it outright. OverflowError: it
            # parses but exceeds what the column can hold, which only surfaces
            # when the query executes.
            raise Http404("No such authenticator") from None
        if (
            authenticator.type == Authenticator.Type.WEBAUTHN
            and mfa_settings.MFA_OWNED_BY_ENTERPRISE
        ):
            return HttpResponseForbidden(
                _(
                    "This security key is managed by your organization and cannot "
                    "be removed here."
                )
            )

        flows.remove_factor(request, authenticator)
        return redirect(self.redirect_url)


@method_decorator(
    [login_required, mfa_recent_required(allow_unenrolled=True)], name="dispatch"
)
class AdminMfaEnrollFactory(MfaContextMixin, View):
    admin = None
    extra_context = None
    template_name = None

    def dispatch(self, request, *args, **kwargs):
        factor_type = kwargs["factor_type"]
        adapter = _adapter_or_404(factor_type)
        if not adapter.supports_enroll:
            raise Http404(f"Factor {factor_type!r} is not enrolled this way")
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, **kwargs):
        return self.render_enroll(request)

    def post(self, request, factor_type):
        assert self.admin is not None
        try:
            flows.attempt_enroll(request, factor_type)
        except flows.FactorRejected:
            return self.render_enroll(request, status=400, error_message=GENERIC_ERROR)
        has_codes = Authenticator.objects.filter(
            user=request.user, type=Authenticator.Type.RECOVERY_CODES
        ).exists()
        if not has_codes:
            return redirect(
                reverse("admin:mfa_recovery_codes", current_app=self.admin.name)
            )
        return redirect(reverse("mfa:mfa_index", current_app=self.admin.name))

    def render_enroll(self, request, status=200, **kwargs):
        context = {
            "adapter": self.adapter,
            "base_template": self.base_template,
            **kwargs,
            **self.adapter.begin_enroll(self, request),
            **(self.extra_context or {}),
        }
        return render(
            request, self.template_name or self.adapter.enroll_template, context
        )
