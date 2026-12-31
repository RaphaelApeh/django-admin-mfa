import abc

from django.db.models import Model

from admin_mfa.conf import settings


class BaseBackend(abc.ABC):
    """Abstract base class for MFA provider backend integrations.

    Subclasses implement provider-specific activation, deactivation,
    verification, and recovery-code operations while reusing shared helpers
    for model access, context building, and backend naming.
    """

    model = None
    name = None

    def __init__(self, request=None):
        """Initialize the backend with an optional current HTTP request.

        :param request: Optional Django HTTP request associated with this backend instance.
        """
        self.request = request

    def _set_view(self, view_class, request, default, **kwargs):
        """Dispatch a class-based view with optional default initialization kwargs.

        :param view_class: Django class-based view to invoke.
        :param request: Current Django HTTP request.
        :param default: Optional mapping of kwargs passed to ``as_view()``.
        :returns: HTTP response returned by the view.
        """
        return view_class.as_view(**(default or {}))(request, **kwargs)

    @abc.abstractmethod
    def is_enabled(self, user, opt=None):
        """Return whether the given user has MFA enabled.

        :param user: Django user instance to check.
        :param opt: Optional provider-specific flag or authenticator filter.
        :returns: ``True`` if MFA is enabled for ``user``, otherwise ``False``.
        """
        return False

    @abc.abstractmethod
    def totp_activate(self, user, request=None, data=None):
        """Activate TOTP authentication and recovery codes for a user.

        :param user: Django user instance to enroll.
        :param request: Optional Django HTTP request.
        :param data: Optional mapping of activation input data.
        :returns: Newly generated recovery codes, if returned by the provider.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def totp_deactivate(self, user, request=None, data=None):
        """Deactivate TOTP authentication and recovery codes for a user.

        :param user: Django user instance to unenroll.
        :param request: Optional Django HTTP request.
        :param data: Optional mapping of deactivation input data.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def get_recovery_codes(self, user, request=None, data=None):
        """Return the user's unused recovery codes.

        :param user: Django user instance.
        :param request: Optional Django HTTP request.
        :param data: Optional provider-specific input data.
        :returns: Collection of unused recovery codes.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def regenerate_recovery_codes(self, user, request=None, data=None):
        """Regenerate recovery codes for a user.

        :param user: Django user instance.
        :param request: Optional Django HTTP request.
        :param data: Optional provider-specific input data.
        :returns: Newly generated recovery codes.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def verify(self, request, user, data):
        """Verify an MFA challenge response submitted by a user.

        :param request: Current Django HTTP request.
        :param user: Django user instance being verified.
        :param data: Mapping containing verification input (for example, a TOTP or recovery code).
        :returns: ``True`` if verification succeeds, otherwise ``False``.
        """
        raise NotImplementedError

    def get_model(self) -> type[Model]:
        """Return the authenticator model class configured on this backend.

        :raises AssertionError: If ``model`` is ``None``.
        :returns: Django model class for authenticators.
        """
        assert (
            self.model is not None
        ), f"model attribute is required to use {type(self).__qualname__:!r}.get_model()"
        return self.model

    def get_authenticators(self, user):
        """Return the user's authenticators ordered by creation time.

        :param user: Django user instance.
        :returns: QuerySet of authenticator records for ``user``.
        """
        return self.get_model().objects.filter(user=user).order_by("created_at")

    def get_recovery_authenticators(self, user):
        """Return recovery-code authenticators or codes for the user.

        Subclasses may override this method to expose provider-specific recovery
        records or unused codes.

        :param user: Django user instance.
        :returns: Collection of recovery authenticators or codes (empty by default).
        """
        return []

    def extra_context(self, request):
        """Build extra template context for MFA admin views.

        :param request: Authenticated Django HTTP request.
        :raises AssertionError: If ``request.user`` is not authenticated.
        :returns: Dict containing backend metadata, authenticators, and recovery-code state.
        """
        assert request.user.is_authenticated
        user = request.user
        return {
            "mfa_backend": self,
            "is_configured": self.is_configured(request),
            "authenticators": self.get_authenticators(user),
            "recovery_codes": self.get_recovery_authenticators(user),
            "unused_codes": self.get_recovery_codes(user),
            "recovery_codes_enabled": self.recovery_enabled(user),
        }

    def recovery_enabled(self, user):
        """Return whether the user has a recovery-codes authenticator.

        :param user: Django user instance.
        :returns: ``True`` if a recovery-codes authenticator exists, otherwise ``False``.
        """
        return (
            self.get_model()
            .objects.filter(type=self.model.Type.RECOVERY_CODES)
            .exists()
        )

    def extra_urls(self, site):
        """Return additional URL patterns to mount on the admin site.

        :param site: Django admin site instance.
        :returns: List of URL patterns (empty by default).
        """
        return []

    def is_configured(self, request):
        """Return whether the backend is configured for the current request.

        :param request: Current Django HTTP request.
        :returns: ``True`` by default.
        """
        return True

    def get_name(self) -> str:
        """Return the backend's configured name or class qualified name.

        :returns: String identifier for this backend.
        """
        if self.name:
            return self.name
        return type(self).__qualname__
