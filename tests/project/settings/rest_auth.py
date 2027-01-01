from .base import *

INSTALLED_APPS += [
    "rest_framework",
    "rest_framework.authtoken",
    "dj_rest_auth",
    "dj_rest_auth.mfa",
]

# ADMIN_MFA = {"BACKEND": "admin_mfa.backends.rest_auth.RestAuthBackend"}
ADMIN_MFA["BACKEND"] = "admin_mfa.backends.rest_auth.RestAuthBackend"
