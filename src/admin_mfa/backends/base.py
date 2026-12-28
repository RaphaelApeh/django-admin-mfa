import abc

from django.db.models import Model


class BaseBackend(abc.ABC):
    model = None
    name = None
    index_template = None
    authentication_template = None
    activate_form_template = None
    recovery_code_template = None

    def __init__(self, request=None):
        self.request = request

    def _set_view(self, view_class, request, default, **kwargs):
        return view_class.as_view(**(default or {}))(request, **kwargs)

    @abc.abstractmethod
    def is_enabled(self, user, opt=None):
        return False

    @abc.abstractmethod
    def totp_activate(self, user, request=None, data=None):
        raise NotImplementedError

    @abc.abstractmethod
    def totp_deactivate(self, user, request=None, data=None):
        raise NotImplementedError

    @abc.abstractmethod
    def get_recovery_codes(self, user, request=None, data=None):
        raise NotImplementedError

    @abc.abstractmethod
    def regenerate_recovery_codes(self, user, request=None, data=None):
        raise NotImplementedError

    def get_model(self) -> type[Model]:
        assert self.model is not None, (
            f"model attribute is required to use {type(self).__qualname__:!r}.get_model()"
        )
        return self.model

    def extra_context(self, request):
        return {
            "mfa_backend": self,
            "is_configured": self.is_configured(request),
        }

    def extra_urls(self, site):
        return []

    @abc.abstractmethod
    def index_view(self, request, default=None, **kwargs): ...

    @abc.abstractmethod
    def authenticate_view(self, request, default=None, **kwargs): ...

    @abc.abstractmethod
    def totp_activate_view(self, request, default=None, **kwargs): ...

    @abc.abstractmethod
    def totp_deactivate_view(self, request, default=None, **kwargs): ...

    @abc.abstractmethod
    def recovery_codes_view(self, request, default=None, **kwargs): ...

    def is_configured(self, request):
        return True

    def get_name(self) -> str:
        if self.name:
            return self.name
        return type(self).__qualname__
