from unittest.mock import patch
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from quiz_app.models import Quiz

MOCK_AI_DATA = {
    "title": "Python Basics",
    "description": "Test Quiz",
    "questions": [
        {
            "question_title": f"Question {i}",
            "question_options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option A",
        }
        for i in range(1, 11)
    ],
}

class QuizListCreateTests(APITestCase):
    """Test suite for listing and creating quizzes via the API."""

    def setUp(self):
        """Sets up the quiz list-create endpoint URL and creates a test user."""
        self.url = reverse("quiz-list-create")
        self.user = User.objects.create_user(username="testUser", password="StrongPassword123!")

    def test_unauthenticated_access_401(self):
        """Tests that unauthenticated GET and POST requests return HTTP 401."""
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.post(self.url, {}).status_code, status.HTTP_401_UNAUTHORIZED)

    @patch("quiz_app.api.views.generate_quiz_from_transcript", return_value=MOCK_AI_DATA)
    @patch("quiz_app.api.views.transcribe_audio", return_value="Dummy transcript")
    @patch("quiz_app.api.views.download_audio", return_value="dummy.mp3")
    def test_create_quiz_with_share_url_201(self, mock_dl, mock_tr, mock_ai):
        """Tests that a valid YouTube share URL creates a 10-question quiz and normalizes the URL."""
        self.client.force_authenticate(user=self.user)
        share_url = "https://" + "youtu.be/6qv4Frk_row?si=SCUchybGc_SHNo7V"
        expected_url = f"https://www.youtube.com/watch?v=6qv4Frk_row"
        response = self.client.post(self.url, {"url": share_url}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["video_url"], expected_url)
        self.assertEqual(len(response.data["questions"]), 10)

    def test_create_quiz_invalid_url_400(self):
        """Tests that submitting a non-YouTube URL returns HTTP 400."""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"url": "https://www.example.de"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_user_quizzes_200(self):
        """Tests that authenticated users can retrieve their own quizzes."""
        self.client.force_authenticate(user=self.user)
        Quiz.objects.create(user=self.user, title="My Quiz", video_url="https://www.youtube.com/watch?v=6qv4Frk_row")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

