import abc

from django.core.exceptions import ImproperlyConfigured
from django.db.models import Model
from django.http import HttpResponse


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

    def get_model(self) -> type[Model]:
        assert self.model is not None, \
        f"model attribute is required to use {type(self).__qualname__:!r}.get_model()"
        return self.model

    def extra_context(self, request):
        return {}

    @abc.abstractmethod
    def index_view(self, request, default=None, **kwargs):
        ...

    @abc.abstractmethod
    def authentication_view(self, request, default=None, **kwargs):
        ...

    @abc.abstractmethod
    def totp_activate_view(self, request, default=None, **kwargs):
        ...

    @abc.abstractmethod
    def totp_deactivate_view(self, request, default=None, **kwargs):
        ...

    @abc.abstractmethod
    def download_recovery_view(self, request, default=None, **kwargs):
        ...

    @abc.abstractmethod
    def recovery_codes_view(self, request, default=None, **kwargs):
        ...

    @abc.abstractmethod
    def generate_recovery_code_view(self, request, default=None, **kwargs):
        ...

    def is_configured(self, request):
        return True

    def get_name(self) -> str:
        if self.name:
            return self.name
        return type(self).__qualname__