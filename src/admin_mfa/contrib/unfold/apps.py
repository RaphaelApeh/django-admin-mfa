from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AdminMfaUnfoldAppConfig(AppConfig):
    name = "admin_mfa.contrib.unfold"
    verbose_name = _("Admin MFA Unfold")
    label = "admin_mfa_unfold"
