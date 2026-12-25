from django.contrib.auth.models import User
from django.db import models

class Quiz(models.Model):
    """Represents a quiz generated from a video URL and owned by a user."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="quizzez")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    video_url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Returns the title of the quiz."""
        return self.title

class Question(models.Model):
    """Represents a multiple-choice question belonging to a specific quiz."""

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    question_title = models.CharField(max_length=500)
    question_options = models.JSONField()
    answer = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Returns the title text of the question."""
        return self.question_title
