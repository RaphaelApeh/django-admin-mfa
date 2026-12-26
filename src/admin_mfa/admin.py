from django.contrib import admin
from django.urls import path, reverse
from django.http import HttpResponseRedirect
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import REDIRECT_FIELD_NAME

from .backends import get_backend
from .conf import settings
from .views import AdminMfaLoginView


class MfaAdminSite(admin.AdminSite):
    mfa_index_template = "admin/mfa/index.html"
    mfa_authentication_template = "admin/mfa/authentication.html"
    mfa_activate_template = "admin/mfa/activate.html"
    mfa_deactivate_template = "admin/mfa/deactivate.html"
    mfa_reauthenticate_template = "admin/mfa/reauthenticate.html"
    mfa_recovery_codes_template = "admin/mfa/recovery_codes.html"
    mfa_generate_recovery_template = "admin/mfa/recovery_code_gen.html"

    def each_context(self, request):
        ret = super().each_context(request)
        ret.update(
            {
                "mfa_backend": get_backend(request),
                "is_configured": get_backend(request).is_configured(request),
            }
        )
        return ret

    def mfa_context(self, request, template_name, **kwargs):
        extra_context = get_backend().extra_context(request)
        context = {
            "extra_context": {
                **self.each_context(request),
                **extra_context,
            },
            "template_name": template_name,
            **kwargs,
        }
        return context

    def has_permission(self, request):
        if not super().has_permission(request):
            return False
        if request.path == reverse("admin:mfa_index", current_app=self.name):
            return True
        if settings.REQUIRED:
            # TODO: add a is_verified method to check if the user has mfa activated.
            return get_backend().is_enabled(request.user)
        return True

    def login(self, request, extra_context=None):
        from django.contrib.admin.forms import AdminAuthenticationForm

        redirect_url = AdminMfaLoginView().get_redirect_url(request) or reverse(
            "admin:index", current_app=self.name
        )
        if request.method == "GET" and self.has_permission(request):
            return HttpResponseRedirect(redirect_url)

        context = {
            "extra_context": {
                **(extra_context or {}),
                **self.each_context(request),
                "title": _("Log in"),
                "subtitle": None,
                "app_path": request.get_full_path(),
                "username": request.user.get_username(),
                REDIRECT_FIELD_NAME: redirect_url,
            },
            "authentication_form": self.login_form or AdminAuthenticationForm,
            "template_name": self.login_template or "admin/login.html",
        }
        request.current_app = self.name
        return AdminMfaLoginView.as_view(**context)(request)

    def get_urls(self):
        my_urls = [
            path("mfa/", self.admin_view(self.mfa_index_view), name="mfa_index"),
            path(
                "mfa/authenticate/",
                self.mfa_authentication_view,
                name="mfa_authenticate",
            ),
            path(
                "mfa/reauthenticate/",
                self.admin_view(self.mfa_reauthenticate_view),
                name="mfa_reauthenticate",
            ),
            path(
                "mfa/activate/",
                self.admin_view(self.mfa_activate_view),
                name="mfa_activate",
            ),
            path(
                "mfa/deactivate/",
                self.admin_view(self.mfa_deactivate_view),
                name="mfa_deactivate",
            ),
            path(
                "mfa/recovery_codes/",
                self.admin_view(self.mfa_recovery_codes_view),
                name="mfa_recovery_codes",
            ),
            path(
                "mfa/recovery_codes/download/",
                self.admin_view(self.mfa_download_recovery_view),
                name="mfa_download_recovery",
            ),
            path(
                "mfa/recovery_codes/generate/",
                self.admin_view(self.mfa_generate_recovery_code_view),
                name="mfa_recovery_generate",
            ),
        ]
        return my_urls + super().get_urls()

    def mfa_index_view(self, request, **kwargs):
        default = self.mfa_context(
            request, settings.TEMPLATES.get("index") or self.mfa_index_template
        )
        request.current_app = self.name
        return get_backend().index_view(request, default, **kwargs)

    def mfa_authentication_view(self, request, **kwargs):
        default = self.mfa_context(
            request,
            settings.TEMPLATES.get("authentication")
            or self.mfa_authentication_template,
        )
        request.current_app = self.name
        return get_backend().authentication_view(request, default, **kwargs)

    def mfa_reauthenticate_view(self, request, **kwargs):
        default = self.mfa_context(
            request,
            settings.TEMPLATES.get("reauthenticate")
            or self.mfa_reauthenticate_template,
        )
        request.current_app = self.name
        return get_backend().reauthenticate_view(request, default, **kwargs)

    def mfa_activate_view(self, request, **kwargs):
        default = self.mfa_context(
            request, settings.TEMPLATES.get("activate") or self.mfa_activate_template
        )
        request.current_app = self.name
        return get_backend().totp_activate_view(request, default, **kwargs)

    def mfa_recovery_codes_view(self, request, **kwargs):
        default = self.mfa_context(
            request,
            settings.TEMPLATES.get("recovery_codes")
            or self.mfa_recovery_codes_template,
        )
        request.current_app = self.name
        return get_backend().recovery_codes_view(request, default, **kwargs)

    def mfa_deactivate_view(self, request, **kwargs):
        default = self.mfa_context(
            request,
            settings.TEMPLATES.get("deactivate") or self.mfa_deactivate_template,
            success_url=reverse("admin:mfa_index", current_app=self.name),
        )
        request.current_app = self.name
        return get_backend().totp_deactivate_view(request, default, **kwargs)

    def mfa_download_recovery_view(self, request):
        request.current_app = self.name
        return get_backend().download_recovery_view(request, None)

    def mfa_generate_recovery_code_view(self, request, **kwargs):
        default = self.mfa_context(
            request,
            settings.TEMPLATES.get("generate") or self.mfa_generate_recovery_template,
        )
        request.current_app = self.name
        return get_backend().generate_recovery_code_view(request, default, **kwargs)
