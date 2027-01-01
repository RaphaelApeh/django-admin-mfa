from django.test import TestCase

from admin_mfa.backends.otp import OTPBackend
from .test_backend import TestMfaBaseBackend


class TestDjangoOtpBackend(TestMfaBaseBackend, TestCase):
    backend_class = OTPBackend
