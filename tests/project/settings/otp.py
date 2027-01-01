from .base import *


# Django Unfold and jazzmin
# INSTALLED_APPS.insert(1, "jazzmin")
# INSTALLED_APPS.insert(1, "unfold")

INSTALLED_APPS += [
    "django_otp",
    "django_otp.plugins.otp_totp",
    "django_otp.plugins.otp_static"
]

MIDDLEWARE += (
    "django_otp.middleware.OTPMiddleware",
)

ADMIN_MFA["BACKEND"] = "admin_mfa.backends.otp.OTPBackend"
