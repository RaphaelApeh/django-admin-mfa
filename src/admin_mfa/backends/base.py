import abc

from django.db.models import Model


class BaseBackend(abc.ABC):
    model = None
    name = None

    def __init__(self, request=None):
        self.request = request

    def _set_view(self, view_class, request, default, **kwargs):
        return view_class.as_view(**(default or {}))(request, **kwargs)

    @abc.abstractmethod
    def is_enabled(self, user, opt=None):
        """
        Return True if user has mfa enabled.
        """
        return False

    @abc.abstractmethod
    def totp_activate(self, user, request=None, data=None):
        """
        Activate TOTP and Recovery Codes.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def totp_deactivate(self, user, request=None, data=None):
        """
        Deactivate user TOTP and Recovery codes.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def get_recovery_codes(self, user, request=None, data=None):
        """
        Get user unused recovery codes
        """
        raise NotImplementedError

    @abc.abstractmethod
    def regenerate_recovery_codes(self, user, request=None, data=None):
        """
        Regenerate user recovery codes.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def verify(self, request, user, data):
        raise NotImplementedError

    def get_model(self) -> type[Model]:
        assert (
            self.model is not None
        ), f"model attribute is required to use {type(self).__qualname__:!r}.get_model()"
        return self.model

    def get_authenticators(self, user):
        """User authenticator queryset"""
        return self.get_model().objects.filter(user=user).order_by("created_at")

    def get_recovery_authenticators(self, user):
        """Get all users recovery codes"""
        return []

    def extra_context(self, request):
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
        return (
            self.get_model()
            .objects.filter(type=self.model.Type.RECOVERY_CODES)
            .exists()
        )

    def extra_urls(self, site):
        return []

    def is_configured(self, request):
        return True

    def get_name(self) -> str:
        if self.name:
            return self.name
        return type(self).__qualname__
