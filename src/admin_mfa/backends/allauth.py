import base64
from contextlib import suppress

from allauth.account.internal.flows.login import record_authentication
from allauth.account.utils import perform_login as allauth_perform_login
from allauth.mfa.models import Authenticator
from allauth.mfa.totp.internal import flows
from allauth.mfa.totp.forms import ActivateTOTPForm, DeactivateTOTPForm
from allauth.mfa.adapter import get_adapter
from allauth.mfa.utils import is_mfa_enabled
from django.http import HttpResponseRedirect
from allauth.core.exceptions import ReauthenticationRequired
from django.urls import reverse
from allauth.mfa.recovery_codes.internal import flows as recovery_flows
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.db import transaction

from .base import BaseBackend


class AllauthBackend(BaseBackend):
    """
    Django Allauth Backend
    """

    name = "allauth"
    model = Authenticator

    def get_totp_authenticator(self, user):
        return (
            self.get_model()
            .objects.filter(user=user, type=self.model.Type.TOTP)
            .first()
        )

    def get_recovery_authenticator(self, user):
        return (
            self.get_model()
            .objects.filter(user=user, type=self.model.Type.RECOVERY_CODES)
            .first()
        )

    def extra_context(self, request):
        kwargs = super().extra_context(request)
        kwargs.update({"authenticators": self.get_totp_authenticator(request.user)})
        return kwargs

    def is_enabled(self, user, opt=None):
        return is_mfa_enabled(user, opt)

    def build_totp_activation(self, request):
        user = request.user
        if self.get_totp_authenticator(request.user):
            raise ValidationError(_("A TOTP authenticator is already registered."))
        form = ActivateTOTPForm(user=user)
        adapter = get_adapter()
        totp_url = adapter.build_totp_url(user, form.secret)
        try:
            svg = adapter.build_totp_svg(totp_url)
            svg_b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
            qr_code = f"data:image/svg+xml;base64,{svg_b64}"
        except ImportError:
            qr_code = ""
        return {
            "secret": form.secret,
            "totp_url": totp_url,
            "qr_code_data_url": qr_code,
        }

    def totp_activate(self, user, request=None, data=None):
        assert request is not None
        if self.get_totp_authenticator(user):
            raise ValidationError(_("TOTP is already enabled."))
        form = ActivateTOTPForm(data or request.POST, user=user)
        if not form.is_valid():
            raise ValidationError(form.errors)
        with transaction.atomic(), suppress(ReauthenticationRequired):
            # Use custom reauthenticate method
            _, recovery_auth = flows.activate_totp(request, form)
        if recovery_auth is None:
            return []
        return recovery_auth.wrap().get_unused_codes()

    def totp_deactivate(self, user, request=None, data=None):
        assert request is not None
        auth = self.get_totp_authenticator(user)
        if auth is None:
            raise ValidationError(_("No TOTP authenticator is registered."))
        form = DeactivateTOTPForm(data=data or {}, authenticator=auth)
        if not form.is_valid():
            raise ValidationError(form.errors)
        flows.deactivate_totp(request, auth)

    def get_recovery_codes(self, user, request=None, data=None):
        assert request is not None
        wrapper, can_view = recovery_flows.view_recovery_codes(request)
        if wrapper is None or not can_view:
            return []
        return wrapper.get_unused_codes()

    def regenerate_recovery_codes(self, user, request=None, data=None):
        assert request is not None
        if not self.is_enabled(user):
            raise ValidationError(
                _("MFA must be enabled before generating recovery codes.")
            )
        with transaction.atomic():
            auth = recovery_flows.generate_recovery_codes(request)
        return auth.warp().get_unused_codes()

    def _verify_recovery_codes(self, user, code):
        auth = (
            self.get_authenticators(user)
            .filter(type=Authenticator.Type.RECOVERY_CODES)
            .first()
        )
        if not auth:
            return False
        recovery_codes = auth.wrap()
        return recovery_codes.validate_code(code)

    def _verify_totp(self, user, code):
        auth = (
            self.get_authenticators(user).filter(type=Authenticator.Type.TOTP).first()
        )
        if not auth:
            return False
        return auth.wrap().validate_code(code)

    def verify(self, request, user, data):
        code = data["code"]
        auth = self.get_authenticators(user)
        if not auth:
            return False
        return self._verify_totp(user, code) or self._verify_recovery_codes(user, code)

    def perform_login(self, request, user, redirect_url=None):
        record_authentication(request, user, method="password")
        allauth_perform_login(request, user, redirect_url)
        redirect_url = redirect_url or reverse("admin:index")
        if self.is_enabled(user):
            redirect_url = reverse("admin_mfa:authenticate")
        return HttpResponseRedirect(redirect_url)
