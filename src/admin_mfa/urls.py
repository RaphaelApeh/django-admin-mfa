from django.urls import path, include

from .views import (
    AdminMfaActivateView,
    AdminMfaAuthenticateView,
    AdminMfaDeactivateView,
    AdminMfaIndexView,
    AdminMfaRecoveryCodesView,
    AdminMfaDownloadRecoveryView,
    AdminMfaRecoveryCodesGenView,
    AdminMfaReauthenticateView,
)

admin_mfa_urls = (
    path("recovery_codes/", AdminMfaRecoveryCodesView.as_view(), name="recovery_codes"),
    path("activate/", AdminMfaActivateView.as_view(), name="activate"),
    path("deactivate/", AdminMfaDeactivateView.as_view(), name="deactivate"),
    path("index/", AdminMfaIndexView.as_view(), name="index"),
    path("authenticate/", AdminMfaAuthenticateView.as_view(), name="authenticate"),
    path(
        "reauthenticate/", AdminMfaReauthenticateView.as_view(), name="reauthenticate"
    ),
    path(
        "recovery_codes/download/",
        AdminMfaDownloadRecoveryView.as_view(),
        name="recovery_codes_download",
    ),
    path(
        "recovery_codes/generate/",
        AdminMfaRecoveryCodesGenView.as_view(),
        name="recovery_codes_generate",
    ),
)


urlpatterns = [path("", include((admin_mfa_urls, "admin_mfa")))]
