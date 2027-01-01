from .base import *

INSTALLED_APPS += [
    "django_otp",
    "django_otp.plugins.otp_totp",
    "django_otp.plugins.otp_static"
]

MIDDLEWARE += (
    "django_otp.middleware.OTPMiddleware",
)

ADMIN_MFA["BACKEND"] = "admin_mfa.backends.otp.OTPBackend"
