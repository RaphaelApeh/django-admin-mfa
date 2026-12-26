Installation
============

Requirements
------------

Python 3.11+.

Django 5.2+.

Installation
------------

Adding ``django_admin_mfa`` to an existing project is very easy.

1. Install:

    .. code-block:: bash

        pip install django-admin-mfa[mfa] # django-mfa
        pip install django-admin-mfa[allauth] # django-allauth
        pip install django-admin-mfa[mfa2] # djano-mfa2

2. Add ``admin_mfa`` to your ``INSTALLED_APPS``:

    .. code-block:: python

        INSTALLED_APPS = [
            ...,
            "admin_mfa", # before django.contrib.admin
            "django.contrib.admin",
            # ...
        ]
3. Add a default ``BACKEND`` in `settings.py`:

    .. code-block:: python

        ADMIN_MFA = {
        # e.g django-allauth
        "BACKEND": "admin_mfa.backends.allauth.AllauthBackend",
        #  or django-mfa
        # "admin_mfa.backends.mfa.Mfa2Backend"
        }

    .. note::

        ``django-admin-mfa`` does not implement multi-factor authentication, it integrates with existing mfa liberaries or custom mfa implementation.

That's all 🎉.
