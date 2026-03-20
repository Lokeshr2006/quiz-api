# Quiz API with AI Question Generation

This is my backend assignment submission. I built a REST API using Django that lets users sign up, request a quiz on any topic, and get AI-generated questions back. Built this using Django REST Framework and Google Gemini for the AI part.

## What it does

- Users can register and login
- Logged in users can request a quiz on any topic like "Python basics" or "Cricket history"
- The app calls Google Gemini AI to generate multiple choice questions automatically
- Users can attempt the quiz, submit answers and see their score
- Users can view their quiz history and performance

## Tech used

- Python 3.13 and Django 6.0
- Django REST Framework for building the API
- SimpleJWT for login tokens
- Google Gemini AI (gemini-1.5-flash) for question generation
- SQLite for local development
- PostgreSQL for production deployment

## How to run locally

First make sure you have Python installed. Then:
```
git clone https://github.com/YOURNAME/quiz-api.git
cd quiz-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the root folder and add:
```
SECRET_KEY=any-random-string-here
DEBUG=True
GEMINI_API_KEY=your-key-from-aistudio.google.com
```

Then run:
```
python manage.py migrate
python manage.py runserver
```

API will be running at http://127.0.0.1:8000

## API Endpoints

**Users**
- POST /api/users/register/ - create account
- POST /api/users/login/ - login and get token
- GET /api/users/me/ - view my profile (login required)

**Quizzes**
- POST /api/quizzes/create/ - generate a new quiz using AI (login required)
- GET /api/quizzes/ - browse all quizzes
- GET /api/quizzes/{id}/ - view a specific quiz with questions
- GET /api/quizzes/mine/ - my created quizzes (login required)

**Attempts**
- POST /api/attempts/start/{quiz_id}/ - start attempting a quiz
- POST /api/attempts/submit/{attempt_id}/ - submit answers and get score
- GET /api/attempts/results/{attempt_id}/ - see detailed results
- GET /api/attempts/history/ - all my past attempts

## Database models

I have 7 models. User and UserProfile handle accounts. Quiz, Question and AnswerChoice store the quiz data. QuizAttempt and UserAnswer track what users answered and their scores.

## How the AI part works

When a user creates a quiz I send a prompt to Gemini asking for questions in JSON format. I specify the topic, difficulty and how many questions. Gemini returns the questions and I parse the JSON and save each question and its choices to the database. I added a regex step to strip markdown formatting in case Gemini wraps the JSON in code blocks.

## Problems I faced

The biggest issue was the settings file path. When I ran django-admin startproject it created a nested config/config folder structure which made Django read the wrong settings file. I fixed this by updating manage.py to use config.config.settings as the settings module.

The Google generativeai package was deprecated so I had to switch to the newer google-genai package.

## Notes

For the interview I can explain any part of this code in detail including the JWT auth flow, how the scoring works, how I structured the models and why I made each design decision.