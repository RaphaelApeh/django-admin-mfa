from admin_mfa.contrib.simple_mfa.models import SimpleAuthenticator
from .base import BaseBackend


class SimpleBackend(BaseBackend):
    name = "simple"
    model = SimpleAuthenticator

    def is_enabled(self, user, opt=None):
        return self.model.mfa_is_enabled(user)

    # TODO
