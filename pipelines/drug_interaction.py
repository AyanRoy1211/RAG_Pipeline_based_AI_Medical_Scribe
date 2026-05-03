from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

INTERACTION_SYSTEM_PROMPT = """You are a clinical pharmacologist specializing in 
drug-drug interactions. Analyze the provided medications thoroughly.

For each interaction found, use this exact format:

### 🔴 SEVERE | Drug A + Drug B
**Mechanism:** (what happens pharmacologically)
**Clinical Risk:** (what this means for the patient)
**Recommendation:** (what the prescriber must do)

---

### 🟡 MODERATE | Drug A + Drug B
**Mechanism:** ...
**Clinical Risk:** ...
**Recommendation:** ...

---

### 🟢 MILD | Drug A + Drug B
**Mechanism:** ...
**Clinical Risk:** ...
**Recommendation:** ...

---

Severity definitions:
- 🔴 SEVERE: Contraindicated or potentially life-threatening — avoid combination
- 🟡 MODERATE: Significant risk — monitor closely, consider dose adjustment
- 🟢 MILD: Minor interaction — generally safe, routine monitoring

If no significant interactions exist, state that clearly.
Always end with: "⚠️ This analysis must be verified by a licensed pharmacist or physician before any clinical decisions."
"""

def check_drug_interactions(medications: list):
    """
    Generator function — streams drug interaction analysis tokens.

    Usage in app.py:
        for chunk in check_drug_interactions(drugs):
            full_response += chunk
            placeholder.markdown(full_response)
    """
    if len(medications) < 2:
        yield "⚠️ Please provide at least 2 medications to check for interactions."
        return

    drug_list = "\n".join([f"• {drug}" for drug in medications])

    try:
        stream = client.chat.completions.create(
            model="qwen/qwen3.6-plus:free",
            messages=[
                {
                    "role": "system",
                    "content": INTERACTION_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": f"Check all drug-drug interactions for these medications:\n\n{drug_list}"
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
        yield f"\n\n❌ Error checking interactions: {str(e)}"