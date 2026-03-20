from django.urls import path
from . import views

urlpatterns = [
    path('start/<int:quiz_id>/', views.start_attempt, name='start_attempt'),
    path('submit/<int:attempt_id>/', views.submit_attempt, name='submit_attempt'),
    path('results/<int:attempt_id>/', views.attempt_results, name='attempt_results'),
    path('history/', views.my_history, name='my_history'),
]