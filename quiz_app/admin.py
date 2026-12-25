from django.contrib import admin
from .models import Question, Quiz

class QuestionInLine(admin.TabularInline):
    """Configures inline question editing within the Quiz admin interface."""

    model = Question
    extra = 0

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Customizes the Django admin interface for Quiz models."""

    list_display = ("id", "title", "user", "created_at")
    list_filter = ("user", "created_at")
    search_fields = ("title", "description", "user__username")
    inlines = [QuestionInLine]

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Customizes the Django admin interface for Question models."""
    
    list_display = ("id", "question_title", "quiz", "answer")
    search_fields = ("question_title", "answer")
