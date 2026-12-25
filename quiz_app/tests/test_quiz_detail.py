from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from quiz_app.models import Quiz, Question

class QuizDetailTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="StrongPassword123!")
        self.other = User.objects.create_user(username="other", password="StrongPassword123!")
        self.quiz = Quiz.objects.create(
            user=self.owner, title="Initial Title", description="Desc",
            video_url = "https://www.youtube.com/watch?v=6qv4Frk_row",
        )
        Question.objects.create(
            quiz=self.quiz, question_title="Q1?", question_options=['A', 'B', 'C', 'D'],
        )
        self.url = reverse("quiz-detail", kwargs={"pk": self.quiz.pk})

    def test_unauthenticated_401(self):
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.patch(self.url, {}, format="json").status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.delete(self.url).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_forbidden_for_other_user_403(self):
        self.client.force_authenticate(user=self.other)
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch(self.url, {"title": "denied"}, format="json").status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(self.url).status_code, status.HTTP_403_FORBIDDEN)

    def test_not_found_404(self):
        self.client.force_authenticate(user=self.owner)
        bad_url = reverse("quiz-detail", kwargs={"pk": 999})
        self.assertEqual(self.client.get(bad_url).status_code, status.HTTP_404_NOT_FOUND)

    def test_get_quiz_detail_200(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Initial Title")

    def test_patch_quiz_200_and_invalid_400(self):
        self.client.force_authenticate(user=self.owner)
        res_ok = self.client.patch(self.url, {"title": "Updated Title"}, format="json")
        self.assertEqual(res_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(res_ok.data["title"], "Updated Title")
        res_bad = self.client.patch(self.url, {"title": ""}, format="json")
        self.assertEqual(res_bad.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_quiz_204(self):
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Quiz.objects.filter(pk=self.quiz.pk).exists())

