# Django Allauth Configuration

To use ``django_admin_mfa`` with [django-allauth](https://github.com/pennersr/django-allauth ), follow these steps to configure both packages in your Django project.

1. Update ``INSTALLED_APPS``

   Add ``admin_mfa`` and ``allauth.mfa`` to ``INSTALLED_APPS``:

```py
    INSTALLED_APPS = [
        "admin_mfa",
        ...
        "allauth",
        "allauth.account",
        "allauth.mfa",
    ]
```
2. Add the ``allauth.account.middleware.AccountMiddleware`` to ``MIDDLEWARE``:

```py
    MIDDLEWARE = [
        ...,
        "allauth.account.middleware.AccountMiddleware",
    ]
```
3. Configure the MFA backend

Set the Allauth backend in the ``BACKEND`` field of your ``ADMIN_MFA`` configuration:

```py
    ADMIN_MFA = {
        "BACKEND": "admin_mfa.backends.allauth.AllauthBackend",
        # ...
    }
```

4. Add allauth account url to ``urlpatterns``:

```py
    from django.urls import path, include
    urlpatterns = [
        path("admin/mfa/", include("admin_mfa.urls")),
        # ...
        path("account/", include("allauth.account.urls")),
    ]
```
Done ✨.

Your Django project is now configured to use Django Allauth as the MFA backend for django_admin_mfa.
