from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

class RegistrationTests(APITestCase):
    """Test suite for user registration endpoints and validation rules."""

    def setUp(self):
        """Sets up the registration endpoint URL and a valid test payload."""
        self.url = reverse("register")
        self.valid_payload = {
            "username": "testUser",
            "email": "test@example.de",
            "password": "ValidPassword123!",
            "confirmed_password": "ValidPassword123!"
        }

    def test_register_success_201(self):
        """Tests that valid registration data creates a user and returns HTTP 201."""
        response = self.client.post(self.url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {"detail": "User created successfully!"})
        self.assertTrue(User.objects.filter(username="testUser").exists())

    def test_register_duplicate_username_400(self):
        """Tests that registering with an existing username returns HTTP 400."""
        User.objects.create_user(username="testUser", email="other@example.com", password="pw")
        response = self.client.post(self.url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_email_400(self):
        """Tests that registering with an existing email returns HTTP 400."""
        User.objects.create_user(username="otherUser", email="test@example.de", password="pw")
        response = self.client.post(self.url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_password_missmatch_400(self):
        """Tests that mismatched passwords return HTTP 400."""
        payload = {**self.valid_payload, "confirmed_password": "WrongPassword!"}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_fields_400(self):
        """Tests that incomplete registration payloads return HTTP 400."""
        response = self.client.post(self.url, {"username": "onlyUser"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

