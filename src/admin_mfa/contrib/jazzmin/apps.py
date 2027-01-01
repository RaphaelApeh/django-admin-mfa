from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AdminJazzminAppConfig(AppConfig):

    name = "admin_mfa.contrib.jazzmin"
    label = "admin_mfa_jazzmin"
    verbose_name = _("Admin Mfa Jazzmin")
