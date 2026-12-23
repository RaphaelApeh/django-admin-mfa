Template
--------

``django-admin-mfa`` providers customizable templates for the verification process.

``django-admin-mfa`` template structure:

    .. code-block:: text
        
        templates/
            admin/
                mfa/
                    index.html
                    authentication.html

Override the default templates:

    .. code-block:: python

        ADMIN_MFA = {
        "TEMPLATES": {
                "index": "path/to/template.html",
                "authentication": "..."
            }
        }
