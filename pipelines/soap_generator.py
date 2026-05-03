from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SOAP_SYSTEM_PROMPT = """You are an expert medical scribe. Generate a detailed, 
structured SOAP note from the consultation transcript provided.

Format your response EXACTLY as follows:

## 🟦 SUBJECTIVE
(What the patient reports — symptoms, history, complaints, onset, duration, severity)

## 🟩 OBJECTIVE
(Observable/measurable findings mentioned — vitals, physical exam findings, test results)

## 🟨 ASSESSMENT
(Differential diagnoses or likely diagnosis based on the conversation)

## 🟥 PLAN
(Treatment plan, medications prescribed, tests ordered, follow-up instructions)

## ⚠️ FLAGS
(Any urgent concerns, red flag symptoms, or critical findings requiring immediate attention)

---
If a section has no information from the transcript, write: *Not discussed in this consultation.*
"""

def generate_soap_note(transcript: str):
    """
    Generator function — streams SOAP note tokens for real-time display.

    Usage in app.py:
        for chunk in generate_soap_note(transcript):
            full_soap += chunk
            placeholder.markdown(full_soap)
    """
    try:
        stream = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": SOAP_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"Generate a SOAP note for this consultation:\n\n{transcript}"
                }
            ],
            max_tokens=2000,
            stream=True                     # ← Streaming enabled
        )

        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content         # ← Yield each token

    except Exception as e:
        yield f"\n\n❌ Error generating SOAP note: {str(e)}"