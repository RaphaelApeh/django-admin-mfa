## Setup with django grappelli

To use ``django-admin-mfa`` with [django-grappelli](https://github.com/sehmaschine/django-grappelli), follow these steps:

1. Installation
   ```bash
   uv add django-grappelli
   # or
   uv add django-admin-mfa[grappelli]
   ```
   
2. Add ``admin_mfa.contrib.grappelli`` to ``INSTALLED_APPS``.
   ```py
   INSTALLED_APPS = [
       "grappelli",
       "admin_mfa.contrib.grappelli",
       "admin_mfa",
       # ...
   ]
   ```
```{note}
 Add ``admin_mfa.contrib.grappelli`` before ``admin_mfa``
```

Done. 🥳
