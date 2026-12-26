from django.core.checks import Error

from .conf import settings


def _check_default_backend(app_configs, **kwargs):
    if not settings.BACKEND:
        return [
            Error(
                '"admin_mfa" requires a default backend.'
                "e.g admin_mfa.backend.allauth.AllauthBackend"
            )
        ]
    return []
