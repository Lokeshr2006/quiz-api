from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_quizzes, name='list_quizzes'),
    path('create/', views.create_quiz, name='create_quiz'),
    path('<int:pk>/', views.quiz_detail, name='quiz_detail'),
    path('mine/', views.my_quizzes, name='my_quizzes'),
]