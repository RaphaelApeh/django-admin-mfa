from functools import wraps

from django.urls import reverse
from django.shortcuts import redirect
from django.contrib.auth import REDIRECT_FIELD_NAME

from .conf import settings


_REAUTH_KEY = "_admin_mfa_reauth"


def reauthenticate_required(function=None, *, required=False):
    def view_func(func):
        @wraps(func)
        def _wrapper(request, *args, **kwargs):
            enforce = settings.REAUTH_MANDATORY or required
            if enforce:
                allowed = request.session.pop(_REAUTH_KEY, False)
                if not allowed:
                    return redirect(
                        reverse(
                            "admin_mfa:reauthenticate",
                            query={
                                REDIRECT_FIELD_NAME: request.grequest.get_full_path()
                            },
                        )
                    )
            return func(request, *args, **kwargs)

        return _wrapper

    if function is not None:
        return view_func(function)
    return view_func
