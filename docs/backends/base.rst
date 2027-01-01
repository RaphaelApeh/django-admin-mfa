API Reference
-------------

``BaseBackend``
~~~~~~~~~~~~~~~

.. py:class:: BaseBackend(request=None)

    Abstract base class for MFA provider integrations.

    Subclass it to connect the admin to an MFA provider. A subclass must set
    :py:attr:`model` and implement every method marked *abstract*. The other
    methods are shared helpers that you can use as they are or override.

    :param request: Current HTTP request, stored as ``self.request``.
    :type request: django.http.HttpRequest or None

    .. rubric:: Attributes

    .. py:attribute:: model
        :value: None

        Authenticator model class. It needs ``user``, ``type`` and
        ``created_at`` fields, and a ``Type.RECOVERY_CODES`` choice.

    .. py:attribute:: name
        :value: None

        Optional backend name. See :py:meth:`get_name`.

    .. rubric:: Status

    .. py:method:: is_enabled(user, opt=None)
        :abstractmethod:

        Check whether the user has MFA enabled.

        :param user: Django user instance.
        :param opt: Provider-specific flag or authenticator filter.
        :returns: ``True`` if MFA is enabled.
        :rtype: bool

    .. py:method:: is_configured(request)

        Check whether the backend is configured for this request. Override it
        if your provider needs settings or other setup before use.

        :param request: Current HTTP request.
        :returns: ``True`` by default.
        :rtype: bool

    .. py:method:: recovery_enabled(user)

        Check whether a recovery-codes authenticator exists.

        :param user: Django user instance.
        :rtype: bool

        .. warning::

            The base implementation does not filter by ``user``. It returns
            ``True`` if *any* user has recovery codes.

    .. rubric:: TOTP

    .. py:method:: totp_activate(user, request=None, data=None)
        :abstractmethod:

        Enroll the user in TOTP and create their recovery codes.

        :param user: Django user instance.
        :param request: Current HTTP request.
        :param data: Activation input, as a mapping.
        :returns: The new recovery codes, if the provider returns them.

    .. py:method:: totp_deactivate(user, request=None, data=None)
        :abstractmethod:

        Remove the user's TOTP authenticator and recovery codes.

        :param user: Django user instance.
        :param request: Current HTTP request.
        :param data: Deactivation input, as a mapping.

    .. rubric:: Verification

    .. py:method:: verify(request, user, data)
        :abstractmethod:

        Verify the user's answer to an MFA challenge. Note that ``request``
        comes first here, unlike in the other methods.

        :param request: Current HTTP request.
        :param user: User being verified.
        :param data: Mapping with the TOTP or recovery code.
        :returns: ``True`` if verification succeeds.
        :rtype: bool

    .. rubric:: Recovery codes

    .. py:method:: get_recovery_codes(user, request=None, data=None)
        :abstractmethod:

        Get the user's unused recovery codes.

        :param user: Django user instance.
        :param request: Current HTTP request.
        :param data: Provider-specific input.
        :returns: Collection of unused codes.

    .. py:method:: regenerate_recovery_codes(user, request=None, data=None)
        :abstractmethod:

        Create a new set of recovery codes for the user.

        :param user: Django user instance.
        :param request: Current HTTP request.
        :param data: Provider-specific input.
        :returns: The new codes.

    .. py:method:: get_recovery_authenticators(user)

        Get the user's recovery records or codes. Override it to expose your
        provider's data.

        :param user: Django user instance.
        :returns: An empty list by default.

    .. rubric:: Helpers

    .. py:method:: get_model()

        Get the configured authenticator model.

        :returns: :py:attr:`model`.
        :rtype: type[django.db.models.Model]
        :raises AssertionError: If :py:attr:`model` is ``None``.

    .. py:method:: get_authenticators(user)

        Get the user's authenticators, oldest first.

        :param user: Django user instance.
        :rtype: django.db.models.QuerySet

    .. py:method:: extra_context(request)

        Build the template context for the MFA admin views.

        :param request: Request with an authenticated user.
        :raises AssertionError: If the user is not authenticated.
        :returns: A dict with these keys:

        .. list-table::
            :header-rows: 1

            * - Key
              - Value
            * - ``mfa_backend``
              - This backend instance
            * - ``is_configured``
              - :py:meth:`is_configured`
            * - ``authenticators``
              - :py:meth:`get_authenticators`
            * - ``recovery_codes``
              - :py:meth:`get_recovery_authenticators`
            * - ``unused_codes``
              - :py:meth:`get_recovery_codes`
            * - ``recovery_codes_enabled``
              - :py:meth:`recovery_enabled`

    .. py:method:: get_name()

        Get the backend's name.

        :returns: :py:attr:`name` if set, otherwise the class's qualified name.
        :rtype: str
