from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AdminGrappelliAppConfig(AppConfig):

    name = "admin_mfa.contrib.grappelli"
    label = "admin_mfa_grappelli"
    verbose_name = _("Admin Mfa Grappelli")
