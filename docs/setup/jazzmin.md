## Setup with django jazzmin

To setup ``django-admin-mfa`` with [django-jazzmin](https://github.com/farridav/django-jazzmin)
, follow these steps:

1. Installation
   ```bash
   uv add django-jazzmin
   ```
2. Update ``INSTALLED_APPS``.

   Add ``admin_mfa.contrib.jazzmin`` to ``INSTALLED_APPS``.
   ```py
   INSTALLED_APPS = [
       "jazzmin",
       "admin_mfa.contrib.jazzmin",
       "admin_mfa",
       # ...
   ]
   ```
> [!NOTE]
> Make sure ``admin_mfa.contrib.jazzmin`` appears before ``admin_mfa``

That's it! You're ready to use ``django-admin-mfa`` with ``django-jazzmin``.
