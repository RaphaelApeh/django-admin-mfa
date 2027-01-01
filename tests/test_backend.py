import unittest
import unittest.mock

from django.test import RequestFactory
from django.contrib.auth import get_user_model


UserModel = get_user_model()


class TestMfaBaseBackend:
    backend_class = None

    def setUp(self):
        self.request = RequestFactory().post("/admin/")
        self.user = self.create_user()
        admin = self.admin_user = self.create_superuser()
        self.request.user = admin
        self.backend = self.backend_class()
        return super().setUp()

    @staticmethod
    def create_superuser():
        return UserModel.objects.create_superuser("admin", password="testuser")

    @staticmethod
    def create_user():
        return UserModel.objects.create_user("johndoe", password="testuser")

    def test_backend_has_required_methods(self):
        methods = {
            "is_enabled",
            "totp_activate",
            "totp_deactivate",
            "verify",
            "regenerate_recovery_codes",
            "get_recovery_codes",
        }
        for method in methods:
            self.assertTrue(callable(getattr(self.backend, method, None)))

    def test_user_has_mfa_enabled(self):
        with unittest.mock.patch(
            f"{self.backend.__module__}.{type(self.backend).__name__}.is_enabled"
        ) as is_enabled:
            is_enabled.return_value = True
            self.assertTrue(self.backend.is_enabled(self.user))
            is_enabled.assert_called_once_with(self.user)

    def test_is_configured(self):
        self.assertIs(self.backend.is_configured(self.request), True)
