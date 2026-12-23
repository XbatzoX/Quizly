from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

class LogoutTests(APITestCase):
    def setUp(self):
        self.logout_url = reverse("logout")
        self.user = User.objects.create_user(username="testUser", password="StrongPassword123!")

    def test_logout_success_200_and_clears_cookies(self):
        self.client.post(reverse("login"), {"username": "testUser", "password": "StrongPassword123!"}, format="json")
        response = self.client.post(self.logout_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("Log-Out successfully!", response.data["detail"])
        self.assertEqual(response.cookies["access_token"].value, "")
        self.assertEqual(response.cookies["refresh_token"].value, "")

    def test_logout_unauthenticated_401(self):
        response = self.client.post(self.logout_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)