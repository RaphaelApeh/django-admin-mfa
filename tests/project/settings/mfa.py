from .base import *

INSTALLED_APPS.insert(0, "admin_mfa.contrib.unfold")
INSTALLED_APPS.insert(2, "unfold")

INSTALLED_APPS += [
    "django_mfa"
]


MIDDLEWARE += (
    "django_mfa.middleware.MfaMiddleware",
)

ADMIN_MFA["BACKEND"] = "admin_mfa.backends.mfa.MfaBackend"
ADMIN_MFA["REAUTH_MANDATORY"] = False

MFA_FIDO2_RP_ID = "localhost"

AUTHENTICATION_BACKENDS += (
    'django_mfa.backends.WebAuthnBackend',
)