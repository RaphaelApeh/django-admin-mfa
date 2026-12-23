from allauth.mfa.base import views
from allauth.mfa.models import Authenticator
from allauth.mfa.utils import is_mfa_enabled

from .base import BaseBackend


class AllauthBackend(BaseBackend):

    name = "allauth"
    model = Authenticator
    index_template = "admin/mfa/backends/allauth/index.html"
    authentication_template = "admin/mfa/backends/allauth/authentication.html"

    def is_enabled(self, user, opt=None):
        return is_mfa_enabled(user, opt)


    def index_view(self, request, defualt=None, **kwargs):
        defualt = defualt or {}
        return views.IndexView.as_view(**defualt)(request, **kwargs)


    def authentication_view(self, request, defualt=None, **kwargs):        
        return views.AuthenticateView.as_view(**(defualt or {}))(request, **kwargs)
