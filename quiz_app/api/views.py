from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from quiz_app.models import Quiz, Question
from quiz_app.services.gemini_service import generate_quiz_from_transcript
from quiz_app.services.whisper_service import transcribe_audio
from quiz_app.services.youtube_service import download_audio
from .serializers import QuizCreateInputSerializer, QuizDetailSerializer, QuizListSerializer

def save_generated_quiz(user, video_url, data):
    quiz = Quiz.objects.create(
        user = user,
        title = data["title"],
        description = data.get("description", ""),
        video_url = video_url
    )
    for item in data["questions"]:
        Question.objects.create(quiz=quiz, **item)
    return quiz

class QuizListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        quizzes = Quiz.objects.filter(user=request.user).order_by("-created_at")
        serializer = QuizListSerializer(quizzes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        input_serializer = QuizCreateInputSerializer(data=request.data)
        if not input_serializer.is_valid():
            return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        quiz = self.create_quiz_from_url(request.user, input_serializer.validated_data["url"])
        return Response(QuizDetailSerializer(quiz).data, status=status.HTTP_201_CREATED)

    def create_quiz_from_url(self, user, video_url):
        audio_path = download_audio(video_url)
        transcript = transcribe_audio(audio_path)
        quiz_data = generate_quiz_from_transcript(transcript)
        return save_generated_quiz(user, video_url, quiz_data)

    