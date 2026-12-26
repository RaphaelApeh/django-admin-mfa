Settings
-------

Configure Django Admin MFA in your project's ``settings.py``.

``django-admin-mfa`` default settings configuration:

    .. code-block:: python

        ADMIN_MFA = {
        "BACKEND": None,
        "REQUIRED": True,
        "ISSUER": None,
        "METHODS": ("totp",),
        "TEMPLATES": {}
        }
