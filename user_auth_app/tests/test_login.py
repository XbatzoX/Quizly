from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

class LoginTests(APITestCase):
    """Test suite for user login and JWT cookie authentication."""

    def setUp(self):
        """Sets up the login endpoint URL and creates a test user."""
        self.url = reverse("login")
        self.user = User.objects.create_user(
            username="testUser",
            email="test@example.de",
            password="ValidPassword123!",
        )

    def test_login_success_200_and_set_cookies(self):
        """Tests that valid credentials return HTTP 200 and set JWT cookies."""
        payload = {"username": "testUser", "password": "ValidPassword123!"}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["detail"], "Login successfully!")
        self.assertEqual(response.data["user"]["username"], "testUser")
        self.assertIn("access_token", response.cookies)
        self.assertIn("refresh_token", response.cookies)

    def test_login_invalid_credentials_401(self):
        """Tests that invalid credentials return HTTP 401 without setting cookies."""
        payload = {"username": "testUser", "password": "WrongPassword!"}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn("access_token", response.cookies)
