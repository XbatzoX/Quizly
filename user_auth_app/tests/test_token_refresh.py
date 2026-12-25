from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

class TokenRefreshTests(APITestCase):
    """Test suite for refreshing JWT access tokens via HTTP-only cookies."""

    def setUp(self):
        """Sets up the token refresh endpoint URL and creates a test user."""
        self.refresh_url = reverse("token_refresh")
        self.user = User.objects.create_user(username="testUser", password="StrongPassword123!")

    def test_refresh_success_200_and_sets_access_cookie(self):
        """Tests that a valid refresh cookie returns HTTP 200 and sets a new access cookie."""
        self.client.post(reverse("login"), {"username": "testUser", "password": "StrongPassword123!"}, format="json")
        response = self.client.post(self.refresh_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"detail": "Token refreshed"})
        self.assertIn("access_token", response.cookies)

    def test_refresh_missing_cookie_401(self):
        """Tests that a refresh request without a refresh cookie returns HTTP 401."""
        response = self.client.post(self.refresh_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_invalid_cookie_401(self):
        """Tests that a refresh request with an invalid refresh cookie returns HTTP 401."""
        self.client.cookies["refresh_token"] = "invalid-token-string"
        response = self.client.post(self.refresh_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
