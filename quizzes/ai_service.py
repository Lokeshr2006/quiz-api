from google import genai
import json
import re
from django.conf import settings

client = genai.Client(api_key=settings.GEMINI_API_KEY)


def generate_quiz_questions(topic, count, difficulty):
    prompt = f"""
    Generate {count} multiple choice quiz questions about "{topic}".
    Difficulty level: {difficulty}.
    You MUST respond with ONLY valid JSON, nothing else. No explanation, no markdown.
    Use exactly this format:
    {{
      "questions": [
        {{
          "text": "What is the capital of France?",
          "explanation": "Paris has been the capital of France since the 10th century.",
          "choices": [
            {{"text": "London", "is_correct": false}},
            {{"text": "Paris", "is_correct": true}},
            {{"text": "Berlin", "is_correct": false}},
            {{"text": "Rome", "is_correct": false}}
          ]
        }}
      ]
    }}
    """
    try:
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=prompt
        )
        raw_text = response.text
        cleaned = re.sub(r'```json|```', '', raw_text).strip()
        data = json.loads(cleaned)
        return data.get('questions', [])
    except json.JSONDecodeError:
        return []
    except Exception as e:
        print(f"AI generation error: {e}")
        return []
