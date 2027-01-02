<p align="center">
  <img src="logo.png" width="400" alt="django-admin-mfa">
</p>

![Static Badge](https://img.shields.io/badge/in-development-red?style=for-the-badge)
[![GitHub repo](https://img.shields.io/badge/github-repo-blue?logo=github?style=for-the-badge)](https://github.com/RaphaelApeh/django-admin-mfa)
![pre-commit.ci status](https://results.pre-commit.ci/badge/github/RaphaelApeh/django-admin-mfa/main.svg?style=for-the-badge)
![Read the Docs](https://img.shields.io/readthedocs/django-admin-mfa?style=for-the-badge)
![GitHub License](https://img.shields.io/github/license/RaphaelApeh/django-admin-mfa?style=for-the-badge)
![GitHub Repo stars](https://img.shields.io/github/stars/RaphaelApeh/django-admin-mfa?style=for-the-badge)

> [!WARNING]
> This project is currently in development.

Add multi-factor authentication to the admin site.

<p align="center">
  <img src="https://raw.githubusercontent.com/RaphaelApeh/django-admin-mfa/refs/heads/main/demo.gif" alt="Demo" />
</p>
<!-- ![screenshot](docs/screenshot2.jpg) -->
<!-- ![screenshot](docs/screenshot.jpg) -->

## Quick-start

> [!NOTE]
> This quick start uses simple mfa, see [here](https://django-admin-mfa.readthedocs.io/en/latest/backends/index.html) for more backends.

*Install the package*

```bash
uv add django-admin-mfa
# or pip
pip install django-admin-mfa
```

Add ``admin_mfa`` to ``INSTALLED_APPS`` in ``settings.py``

```py
INSTALLED_APPS = [
    "admin_mfa",
    "django.contrib.admin", # before django afmin
    ...
    "admin_mfa.contrib.simple_mfa", # Optional, used in quick start.
]
```

Add a default backend for ``django-admin-mfa``. See [here](https://django-admin-mfa.readthedocs.io/en/latest/settings.html) for more information.

```py
# settings.py

ADMIN_MFA = {
    "BACKEND": "admin_mfa.backends.simple_mfa.SimpleBackend" # NOTE: not yet implemented simple mfa.
}
```

Run migration (Optional).

```bash
py manage.py migrate
```

Add mfa routes to ``url.py``.

```py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/mfa/", include("admin_mfa.urls")),
    path("admin/", admin.urls),
    ...
]
```
Thats it 🥳.

Visit ``/admin/mfa/`` .

![screenshot](docs/screenshot.jpg)

## Features
* Support for multiple MFA backends (``django-allauth``, ``django-mfa``, ``dj-rest-auth``, e.t.c).
* TOTP authentication using authenticator apps.
* Recovery codes for account recovery.
* MFA activation and deactivation.
* MFA verification during admin login. Restrict admin access until MFA verification is complete.
* Integration with Django's built-in admin site.

## Integrations

UI
* [django-unfold](https://github.com/unfoldadmin/django-unfold) - [see guide](TODO)
* [django-jazzmin](https://github.com/farridav/django-jazzmin) - [see guide](https://django-admin-mfa.readthedocs.io/en/latest/setup/jazzmin.html)
* [django-grappelli](https://github.com/sehmaschine/django-grappelli) - [see guide](https://django-admin-mfa.readthedocs.io/en/latest/setup/grapplli.html)

Backends

* [django-allauth](https://github.com/pennersr/django-allauth) - [see guide](https://django-admin-mfa.readthedocs.io/en/latest/setup/allauth.html)
* [django-mfa](https://github.com/MicroPyramid/django-mfa) - [see guide](https://django-admin-mfa.readthedocs.io/en/latest/setup/mfa.html)
* [django-otp](https://github.com/django-otp/django-otp) - [see guide](TODO)
* [dj-rest-auth](https://github.com/iMerica/dj-rest-auth) - [see guide](https://django-admin-mfa.readthedocs.io/en/latest/setup/rest.html)

I am using a custom implementation?
See [implementating a custom backend](https://django-admin-mfa.readthedocs.io/en/latest/setup/custom.html), or my package is not here send a PR.

## Documentation

Please see [django-admin-mfa.readthedocs.io](http://django-admin-mfa.readthedocs.io/en/latest/).

## Contributing

Read the [contribution guide](CONTRIBUTING.md).

## License

This project is license under the ISC license.
