from django.contrib.auth.views import LoginView

from .backends import get_backend


class AdminMfaLoginView(LoginView):

    def form_valid(self, form):
        assert self.request is not None
        user  = form.get_user()
        backend = get_backend()
        if hasattr(backend, "perform_login"):
            return backend.perform_login(self.request, user)
        return super().form_valid(form)
    
