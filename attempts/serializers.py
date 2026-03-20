from rest_framework import serializers
from .models import QuizAttempt, UserAnswer


class UserAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.text', read_only=True)
    selected_text = serializers.CharField(source='selected_choice.text', read_only=True)
    explanation = serializers.CharField(source='question.explanation', read_only=True)

    class Meta:
        model = UserAnswer
        fields = ['question_text', 'selected_text', 'is_correct', 'explanation']


class AttemptResultSerializer(serializers.ModelSerializer):
    answers = UserAnswerSerializer(many=True, read_only=True)
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)

    class Meta:
        model = QuizAttempt
        fields = ['id', 'quiz_title', 'score', 'correct_answers',
                  'total_questions', 'status', 'started_at', 'completed_at', 'answers']