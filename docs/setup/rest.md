# Django Rest Auth Configuration

To use ``django_admin_mfa`` with [dj-rest-auth](https://github.com/iMerica/dj-rest-auth ), follow these steps to configure both packages in your Django project.

1. Update ``INSTALLED_APPS``

   Add ``admin_mfa`` and ``dj_rest_auth.mfa`` to ``INSTALLED_APPS``:

```py
    INSTALLED_APPS = [
        "admin_mfa",
        ...
        "rest_framework",
        "rest_framework.authtoken",
        "dj_rest_auth",
        "dj_rest_auth.mfa",
    ]
```

2. Configure settings
   ```python
   ADMIN_MFA = {
       "BACKEND": "admin_mfa.backends.rest_auth.RestAuthBackend"
    }
   ```
3. Migrate.
   
   ```bash
   python manage.py migrate 
   ```
   
Thats it.
