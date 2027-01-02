from django.apps import apps
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/mfa/", include("admin_mfa.urls")),
    path("admin/", admin.site.urls),
]


if apps.is_installed("allauth.account"):
    urlpatterns += [
        path("accounts/", include("allauth.account.urls")),
    ]
    if apps.is_installed("allauth.mfa"):
        urlpatterns.append(path("accounts/mfa/", include("allauth.mfa.urls")))

if apps.is_installed("django_mfa"):
    urlpatterns += [
        path("mfa/", include("django_mfa.urls"))
    ]