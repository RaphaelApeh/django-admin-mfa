Settings
-------

Configure Django Admin MFA in your project's ``settings.py``.

``django-admin-mfa`` defualt settings configuration:

    .. code-block:: python

        ADMIN_MFA = {
        "BACKEND": "admin_mfa.backends.mfa.Mfa2Backend", # defualt
        "REQUIRED": True,
        "ISSUER": None,
        "METHODS", ("totp",),
        "TEMPLATES": {}
        }