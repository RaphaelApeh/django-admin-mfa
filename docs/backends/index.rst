MFA Backend
-------


``django-admin-mfa`` uses a backend abstraction to support different MFA implementations.

A backend is responsible for communicating with an MFA provider and verifying the user's second authentication factor.

Available backends
------------------

``django-allauth``

``django-mfa``

``dj-rest-auth``

``django-otp``
