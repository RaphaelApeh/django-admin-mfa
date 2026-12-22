API Reference
-------------

BaseBackend
-----------

.. py:class:: BaseBackend

    Base class for implementing MFA provider integrations.

    .. py:method::  is_enabled(user, opt=None)

        Check whether the user has MFA enabled.

        :param user: Django user instance.
        :returns: bool.
    
    .. py:method:: index_view(request, defualt=None, **kwargs)

        Handle the MFA index view.

        :param request: Django HTTP request.

        :returns: HttpResponse

    .. py:method:: authentication_view(request, defualt=None, **kwargs)

        Handle the MFA login.

        :param request: Django HTTP request.

        :param defualt: Default view configuration.

        :returns: HttpResponse

