from django.apps import AppConfig


class AdminMfaApp(AppConfig):

    name = "admin_mfa"
    default = True

    def ready(self):
        from django.contrib import admin

        from .admin import MfaAdminSite
        site = MfaAdminSite()
        admin.site = site
        admin.sites.site = site


class SimpleApp(AppConfig):

    name = "admin_mfa"
