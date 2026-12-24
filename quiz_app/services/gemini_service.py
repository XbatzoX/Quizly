import json
import os
from google import genai
from google.genai import types

QUIZ_PROMPT = """
Erstelle basierend auf dem folgenden Transkript ein Quiz auf Deutsch mit exakt 10 Fragen.
Jede Frage hat genau 4 Antwortoptionen und genau 1 richtige Antwort (muss exakt einer Option entsprechen).
Gib ausschließlich valides JSON in genau diesem Format zurück:
{
  "title": "Kurzer Quiz Titel",
  "description": "Kurze Beschreibung des Quiz",
  "questions": [
    {
      "question_title": "Fragetext?",
      "question_options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Option A"
    }
  ]
}
Transkript:
"""

def generate_quiz_from_transcript(transcript):
    client = genai.Client(api_key=os.environ['GEMINI_API_KEY'])
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=f'{QUIZ_PROMPT}\n{transcript}',
        config=types.GenerateContentConfig(response_mime_type='application/json'),
    )
    return json.loads(response.text)

