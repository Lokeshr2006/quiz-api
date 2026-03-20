from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from .models import QuizAttempt, UserAnswer
from .serializers import AttemptResultSerializer
from quizzes.models import Quiz, AnswerChoice


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_attempt(request, quiz_id):
    try:
        quiz = Quiz.objects.get(pk=quiz_id, is_published=True)
    except Quiz.DoesNotExist:
        return Response({'error': 'Quiz not found'}, status=404)

    attempt = QuizAttempt.objects.create(
        user=request.user,
        quiz=quiz,
        total_questions=quiz.questions.count()
    )
    return Response({
        'attempt_id': attempt.id,
        'quiz_title': quiz.title,
        'total_questions': attempt.total_questions,
        'message': 'Quiz started! Use the attempt_id to submit answers.'
    }, status=201)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_attempt(request, attempt_id):
    try:
        attempt = QuizAttempt.objects.get(pk=attempt_id, user=request.user)
    except QuizAttempt.DoesNotExist:
        return Response({'error': 'Attempt not found'}, status=404)

    if attempt.status == 'completed':
        return Response({'error': 'This attempt is already completed'}, status=400)

    answers_data = request.data.get('answers', [])
    correct_count = 0

    for answer in answers_data:
        question_id = answer.get('question_id')
        choice_id = answer.get('choice_id')
        try:
            choice = AnswerChoice.objects.get(pk=choice_id, question_id=question_id)
            is_correct = choice.is_correct
            UserAnswer.objects.create(
                attempt=attempt,
                question_id=question_id,
                selected_choice=choice,
                is_correct=is_correct
            )
            if is_correct:
                correct_count += 1
        except AnswerChoice.DoesNotExist:
            continue

    total = attempt.total_questions
    score = (correct_count / total * 100) if total > 0 else 0
    attempt.correct_answers = correct_count
    attempt.score = round(score, 2)
    attempt.status = 'completed'
    attempt.completed_at = timezone.now()
    attempt.save()

    profile = request.user.profile
    profile.total_quizzes_taken += 1
    all_scores = list(request.user.attempts.filter(
        status='completed'
    ).values_list('score', flat=True))
    profile.average_score = round(sum(all_scores) / len(all_scores), 2)
    profile.save()

    return Response({
        'message': 'Quiz completed!',
        'score': f"{score:.1f}%",
        'correct': correct_count,
        'total': total,
        'attempt_id': attempt.id
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def attempt_results(request, attempt_id):
    try:
        attempt = QuizAttempt.objects.get(pk=attempt_id, user=request.user)
    except QuizAttempt.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    return Response(AttemptResultSerializer(attempt).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_history(request):
    attempts = QuizAttempt.objects.filter(
        user=request.user, status='completed'
    ).select_related('quiz').order_by('-completed_at')
    return Response(AttemptResultSerializer(attempts, many=True).data)