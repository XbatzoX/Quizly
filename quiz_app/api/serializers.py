from rest_framework import serializers
from quiz_app.models import Question, Quiz
from quiz_app.services.youtube_service import normalize_youtube_url

class QuestionListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "question_title", "question_options", "answer"]

class QuestionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ["id", "question_title", "question_options", "answer", "created_at", "updated_at"]

class QuizListSerializer(serializers.ModelSerializer):
    questions = QuestionListSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "created_at", "updated_at", "video_url", "questions"]

class QuizDetailSerializer(serializers.ModelSerializer):
    questions = QuestionDetailSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "created_at", "updated_at", "video_url", "questions"]

class QuizCreateInputSerializer(serializers.Serializer):
    url = serializers.URLField()

    def validate_url(self, value):
        try:
            return normalize_youtube_url(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))

class QuizUpdateSerializer(serializers.ModelSerializer):
    questions = QuestionListSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ["id", "title", "description", "created_at", "updated_at", "video_url", "questions"]
        read_only_fields = ["id", "created_at", "updated_at", "video_url", "questions"]