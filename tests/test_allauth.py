from django.test import TestCase

from admin_mfa.backends.allauth import AllauthBackend
from .test_backend import TestMfaBaseBackend


class AullauthBackend(TestMfaBaseBackend, TestCase):

    backend_class = AllauthBackend