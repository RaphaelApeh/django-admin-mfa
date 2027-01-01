from .base import *

INSTALLED_APPS += ["allauth", "allauth.account", "allauth.mfa"]


AUTHENTICATION_BACKENDS = (
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
)


MIDDLEWARE += [
    "allauth.account.middleware.AccountMiddleware",
]

ADMIN_MFA["BACKEND"] = "admin_mfa.backends.allauth.AllauthBackend"
