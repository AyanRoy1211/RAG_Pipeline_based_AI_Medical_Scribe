import base64
import json
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

EXTRACTION_PROMPT = """You are a medical prescription parser. 
Extract ALL information visible in this prescription image.

Return ONLY a valid JSON object with this exact structure — no markdown, no extra text:
{
  "patient_name": "",
  "patient_age": "",
  "date": "",
  "doctor_name": "",
  "medications": [
    {
      "drug_name": "",
      "dosage": "",
      "frequency": "",
      "duration": "",
      "route": ""
    }
  ],
  "diagnosis": "",
  "instructions": "",
  "follow_up": ""
}

Rules:
- Use null for any field that is unclear, illegible, or not present
- Extract ALL medications listed, even if handwritten
- Return ONLY the JSON object, nothing else
"""

def encode_image(image_path: str) -> str:
    """Read image file and return base64-encoded string."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def parse_prescription(image_path: str) -> dict:
    """
    Parse a prescription image using vision model.

    NOTE: This is NOT a generator — it returns a dict directly.
    The app uses it as: parsed = parse_prescription(tmp_path)

    The seek(0) fix is applied in app.py before writing to tempfile.
    """
    base64_image = encode_image(image_path)

    response = client.chat.completions.create(
        model="qwen/qwen3.5-9b:free",       # Vision-capable model
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": EXTRACTION_PROMPT
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        max_tokens=1000,
        stream=False                        # NOT streamed — needs full JSON
    )

    raw = response.choices[0].message.content

    if raw is None:
        return {
            "patient_name": None,
            "patient_age": None,
            "date": None,
            "doctor_name": None,
            "medications": [],
            "diagnosis": None,
            "instructions": "Error: No response from vision model",
            "follow_up": None,
            "_parse_error": "Model returned empty response"
        }

    # Strip markdown code fences if model adds them
    clean = raw.strip()
    if clean.startswith("```"):
        clean = clean.split("```")[1]
        if clean.startswith("json"):
            clean = clean[4:]
    clean = clean.strip()

    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        # Fallback — return raw text in a structured way
        return {
            "patient_name": None,
            "patient_age": None,
            "date": None,
            "doctor_name": None,
            "medications": [],
            "diagnosis": None,
            "instructions": raw,    # Put raw response here so user sees something
            "follow_up": None,
            "_parse_error": "Could not parse structured JSON from model response"
        }