from django.test import TestCase

from admin_mfa.backends.mfa import MfaBackend
from .test_backend import TestMfaBaseBackend


class AullauthBackend(TestMfaBaseBackend, TestCase):

    backend_class = MfaBackend