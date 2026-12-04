import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase


class CreateDeploySuperuserTests(TestCase):
    def test_requires_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(CommandError):
                call_command("create_deploy_superuser")

    def test_creates_superuser_once_and_does_not_reset_password(self):
        credentials = {
            "DJANGO_SUPERUSER_USERNAME": "site-admin",
            "DJANGO_SUPERUSER_PASSWORD": "A-Long-Unique-Password-928!",
            "DJANGO_SUPERUSER_EMAIL": "admin@example.com",
        }
        with patch.dict(os.environ, credentials, clear=True):
            call_command("create_deploy_superuser")
            credentials["DJANGO_SUPERUSER_PASSWORD"] = "Another-Long-Password-732!"
            with patch.dict(os.environ, credentials, clear=True):
                call_command("create_deploy_superuser")

        user = get_user_model().objects.get(username="site-admin")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("A-Long-Unique-Password-928!"))
