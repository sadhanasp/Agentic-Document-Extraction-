# src/routing.py
import os
import openai

def detect_doc_type(text: str) -> str:
    """
    Detects document type: 'invoice', 'medical_bill', or 'prescription'.
    Uses LLM unless MOCK_LLM=1.
    """
    # -------------------------
    # MOCK mode for testing
    # -------------------------
    if os.getenv("MOCK_LLM") == "1":
        # Simple heuristic: look for keywords
        t = text.lower()
        if "hospital" in t or "patient" in t:
            return "medical_bill"
        elif "prescription" in t or "medicine" in t:
            return "prescription"
        elif "invoice" in t or "seller" in t:
            return "invoice"
        else:
            return "invoice"  # default
    # -------------------------
    # LLM-based detection
    # -------------------------
    try:
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        prompt = [
            {"role": "system", "content": "Detect document type: invoice, medical_bill, or prescription. Return only the type."},
            {"role": "user", "content": text}
        ]
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=prompt,
            temperature=0
        )
        dt = resp.choices[0].message.content.strip().lower()
        if dt not in ["invoice", "medical_bill", "prescription"]:
            return "invoice"  # fallback
        return dt
    except Exception:
        # fallback if quota exceeded
        return "invoice"
