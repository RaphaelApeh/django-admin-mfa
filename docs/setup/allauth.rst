Django Allauth Configuration
----------------------------

Setting up ``django_admin_mfa`` and django allauth in your is simple.


1. Add ``admin_mfa`` and ``allauth.mfa`` to ``INSTALLED_APPS``:

    .. code-block:: python

    INSTALLED_APPS = [
        "admin_mfa",
        ...
        "allauth",
        "allauth.account",
        "allauth.mfa",
    ]

2. Add the ``allauth.account.middleware.AccountMiddleware`` to ``MIDDLEWARE``:

    .. code-block:: python
    
    MIDDLEWARE = [
        ...,
        "allauth.account.middleware.AccountMiddleware",
    ]

3. Add the allauth backend in ``ADMIN_MFA`` backend field.

    .. code-block:: python

    ADMIN_MFA = {
        "BACKEND": "admin_mfa.backends.allauth.AllauthBackend",
        # ...
    }

4. Add allauth account url to ``urlpatterns``:

    .. code-block:: python

    from django.urls import path, include
    urlpatterns = [
        path("account/", include("allauth.account.urls")),
        ...
    ]

Done ✨.
