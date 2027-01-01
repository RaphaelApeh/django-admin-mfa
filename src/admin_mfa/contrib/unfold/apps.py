from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AdminMfaUnfoldAppConfig(AppConfig):
    name = "admin_mfa.contrib.unfold"
    verbose_name = _("Admin Mfa Unfold")
    label = "admin_mfa_unfold"
