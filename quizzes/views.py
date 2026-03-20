from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from .models import Quiz, Question, AnswerChoice
from .serializers import QuizSerializer, CreateQuizSerializer
from .ai_service import generate_quiz_questions


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_quiz(request):
    serializer = CreateQuizSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    topic = serializer.validated_data['topic']
    difficulty = serializer.validated_data['difficulty']
    question_count = serializer.validated_data['question_count']

    quiz = Quiz.objects.create(
        creator=request.user,
        title=f"Quiz on {topic}",
        topic=topic,
        difficulty=difficulty,
        question_count=question_count,
        status='generating'
    )

    questions_data = generate_quiz_questions(topic, question_count, difficulty)

    if not questions_data:
        quiz.status = 'failed'
        quiz.save()
        return Response({'error': 'AI failed to generate questions. Try again.'}, status=500)

    for i, q_data in enumerate(questions_data):
        question = Question.objects.create(
            quiz=quiz,
            text=q_data['text'],
            explanation=q_data.get('explanation', ''),
            order_index=i + 1
        )
        for choice_data in q_data.get('choices', []):
            AnswerChoice.objects.create(
                question=question,
                text=choice_data['text'],
                is_correct=choice_data['is_correct']
            )

    quiz.status = 'ready'
    quiz.is_published = True
    quiz.save()

    return Response(QuizSerializer(quiz).data, status=201)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_quizzes(request):
    quizzes = Quiz.objects.filter(
        is_published=True, status='ready'
    ).select_related('creator').order_by('-created_at')

    topic = request.query_params.get('topic')
    if topic:
        quizzes = quizzes.filter(topic__icontains=topic)

    return Response(QuizSerializer(quizzes, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def quiz_detail(request, pk):
    try:
        quiz = Quiz.objects.prefetch_related('questions__choices').get(pk=pk, is_published=True)
    except Quiz.DoesNotExist:
        return Response({'error': 'Quiz not found'}, status=404)
    return Response(QuizSerializer(quiz).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_quizzes(request):
    quizzes = Quiz.objects.filter(creator=request.user).order_by('-created_at')
    return Response(QuizSerializer(quizzes, many=True).data)