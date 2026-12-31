from django.test import TestCase

from admin_mfa.backends.rest_auth import RestAuthBackend
from .test_backend import TestMfaBaseBackend


class TestRestAuthBackend(TestMfaBaseBackend, TestCase):
    backend_class = RestAuthBackend
