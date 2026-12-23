from django.contrib import admin
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.decorators import method_decorator

from .backends import get_backend
from .conf import settings
from .forms import MfaVerificationForm  # noqa


class MfaAdminSite(admin.AdminSite):

    mfa_index_template = "admin/mfa/index.html"
    mfa_authentication_template = "admin/mfa/authentication.html"
    verification_form = MfaVerificationForm

    def each_context(self, request):
        ret = super().each_context(request)
        ret.update({
            "mfa_backend": get_backend(request),
            "is_configured": get_backend(request).is_configured(request)
        })
        return ret

    def has_permission(self, request):
        if not super().has_permission(request):
            return False
        if request.path == \
            reverse("admin:mfa_index", current_app=self.name):
            return True
        if settings.REQUIRED:
            # TODO: add a is_verified method to check if the user has mfa activated.
            return get_backend().is_enabled(request.user)
        return True
    
    def login(self, request, extra_context=None):
        # TODO: NOT SURE
        if request.method == "GET" and self.has_permission(request):
            return HttpResponseRedirect(reverse("admin:mfa_index", current_app=self.name))
        return super().login(request, extra_context)            

    def get_urls(self):
        my_urls = [
            path("mfa/", self.admin_view(self.mfa_index_view), name="mfa_index"),
            path("mfa/authenticate/", self.admin_view(self.mfa_authentication_view), name="mfa_authenticate")
        ]
        return my_urls + super().get_urls()

    @method_decorator(login_required)
    def mfa_index_view(self, request, **kwargs):
        extra_context = get_backend().extra_context(request)
        defualt = {
            "extra_context": {
                **self.each_context(request),
                **extra_context
            },
            "template_name": settings.TEMPLATES.get("index") or self.mfa_index_template
        }
        request.current_app = self.name
        return get_backend().index_view(request, defualt, **kwargs)

    @method_decorator(login_required)
    def mfa_authentication_view(self, request, **kwargs):
        extra_context = get_backend().extra_context(request)
        defualt = {
            "extra_context": {
                **self.each_context(request),
                **extra_context,
            },
            "template_name": settings.TEMPLATES.get("authentication") or \
                self.mfa_authentication_template
        }
        request.current_app = self.name
        return get_backend().authentication_view(request, defualt, **kwargs)

