from django.apps import AppConfig


def check():
    from django.core.checks import register

    from .checks import _check_defualt_backend
    register(_check_defualt_backend)


class AdminMfaApp(AppConfig):

    name = "admin_mfa"
    default = True

    def ready(self):
        from django.contrib import admin

        from .admin import MfaAdminSite
        site = MfaAdminSite()
        admin.site = site
        admin.sites.site = site

        check()


class SimpleApp(AppConfig):

    name = "admin_mfa"

    def ready(self):
        check()

