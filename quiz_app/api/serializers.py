from rest_framework import serializers
from quiz_app.models import Question, Quiz
from quiz_app.services.youtube_service import normalize_youtube_url

class QuestionListSerializer(serializers.ModelSerializer):
    """Serializes question data for list views."""

    class Meta:
        model = Question
        fields = ["id", "question_title", "question_options", "answer"]

class QuestionDetailSerializer(serializers.ModelSerializer):
    """Serializes detailed question data including timestamps."""

    class Meta:
        model = Question
        fields = ["id", "question_title", "question_options", "answer", "created_at", "updated_at"]

class QuizListSerializer(serializers.ModelSerializer):
    """Serializes quiz summaries along with nested question lists."""

    questions = QuestionListSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "created_at", "updated_at", "video_url", "questions"]

class QuizDetailSerializer(serializers.ModelSerializer):
    """Serializes complete quiz details along with full question information."""

    questions = QuestionDetailSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "created_at", "updated_at", "video_url", "questions"]

class QuizCreateInputSerializer(serializers.Serializer):
    """Validates the YouTube URL input required to generate a new quiz."""

    url = serializers.URLField()

    def validate_url(self, value):
        """Normalizes and validates that the provided URL is a valid YouTube link."""
        try:
            return normalize_youtube_url(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))

class QuizUpdateSerializer(serializers.ModelSerializer):
    """Serializes editable quiz fields while keeping metadata and questions read-only."""
    
    questions = QuestionListSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "created_at", "updated_at", "video_url", "questions"]
        read_only_fields = ["id", "created_at", "updated_at", "video_url", "questions"]