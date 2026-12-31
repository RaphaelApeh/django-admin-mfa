from django.test import TestCase

from admin_mfa.backends.otp import OTPBackend
from .test_backend import TestMfaBaseBackend


class AullauthBackend(TestMfaBaseBackend, TestCase):
    backend_class = OTPBackend
