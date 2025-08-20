# src/extract.py
import os, json
import openai
from typing import List, Dict
from tenacity import retry, stop_after_attempt, wait_exponential
from rapidfuzz import fuzz
from dotenv import load_dotenv
load_dotenv()  # loads .env into os.environ

from src.schemas import (
    InvoiceSchema,
    MedicalBillSchema,
    PrescriptionSchema,
    schema_json_for_prompt,
    parse_extraction_result,
)
from src.score import combine_conf  # new addition for per-field confidence

# -------------------------
# Utility: render OCR tokens -> plain text
# -------------------------
def render_text_from_pages(pages: List[Dict]) -> str:
    out = []
    for p in pages:
        words = [t["text"] for t in p.get("tokens", []) if t.get("text")]
        out.append(" ".join(words))
    return "\n\n".join(out)

# -------------------------
# Prompt builder
# -------------------------
def build_prompt(doc_type, schema_json, few_shots_text, text):
    system = (
        "You extract fields from documents. "
        "Return STRICT JSON matching the provided schema. No commentary."
    )
    user = f"""
DOC_TYPE: {doc_type}
SCHEMA:
{schema_json}

FEW_SHOTS:
{few_shots_text}

TEXT:
{text}
"""
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]

# -------------------------
# Robust LLM call with retry + fallback
# -------------------------
@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def call_llm(messages, model="gpt-4o-mini", temp=0) -> str:
    if os.getenv("MOCK_LLM") == "1":
        print("[WARN] MOCK_LLM enabled — returning dummy JSON instead of real API call.")
        return json.dumps({
            "doc_type": "invoice",
            "fields": [
                {"name": "invoice_number", "value": "INV-MOCK", "confidence": 0.9}
            ],
            "qa": {}
        })
    try:
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        resp = client.chat.completions.create(
            model=model, messages=messages, temperature=temp
        )
        return resp.choices[0].message.content
    except openai.RateLimitError:
        print("[ERROR] OpenAI quota exceeded. Falling back to mock JSON.")
        return json.dumps({
            "doc_type": "invoice",
            "fields": [
                {"name": "invoice_number", "value": "INV-QUOTA", "confidence": 0.5}
            ],
            "qa": {}
        })

# -------------------------
# JSON repair helper
# -------------------------
def repair_json(raw_text, model="gpt-4o-mini") -> str:
    prompt = [
        {"role": "system", "content": "Fix the invalid JSON below. Return ONLY valid JSON."},
        {"role": "user", "content": raw_text},
    ]
    return call_llm(prompt, model=model, temp=0)

# -------------------------
# BBox lookup for extracted values
# -------------------------
def get_bbox_for_value(value, pages):
    if not value:
        return None
    val = str(value).strip().lower()
    for p in pages:
        tokens = p.get("tokens", [])
        xs, ys = [], []
        for t in tokens:
            tx = str(t.get("text", "")).lower()
            if val in tx or fuzz.partial_ratio(val, tx) > 80:
                x1 = t["left"]
                y1 = t["top"]
                x2 = x1 + t["width"]
                y2 = y1 + t["height"]
                xs.extend([x1, x2])
                ys.extend([y1, y2])
        if xs:
            return {"page": p.get("page_num", 1), "bbox": [min(xs), min(ys), max(xs), max(ys)]}
    return None

# -------------------------
# Few-shot loader (optional)
# -------------------------
def load_fewshots(doc_type: str) -> str:
    fname = f"src/fewshots/{doc_type}_examples.json"
    if os.path.exists(fname):
        try:
            return open(fname, "r", encoding="utf-8").read()
        except:
            return ""
    return ""

# -------------------------
# Main extraction pipeline (updated)
# -------------------------
def extract_with_llm(doc_type: str, pages: List[Dict], model="gpt-4o-mini", temp=0) -> dict:
    # Pick schema
    if doc_type == "invoice":
        schema_json = schema_json_for_prompt(InvoiceSchema)
    elif doc_type == "medical_bill":
        schema_json = schema_json_for_prompt(MedicalBillSchema)
    elif doc_type == "prescription":
        schema_json = schema_json_for_prompt(PrescriptionSchema)
    else:
        raise ValueError(f"Unknown doc_type: {doc_type}")

    # Load few-shots
    few_shots_text = load_fewshots(doc_type)

    # Render OCR text
    text = render_text_from_pages(pages)
    messages = build_prompt(doc_type, schema_json, few_shots_text, text)

    # Call LLM (with fallback)
    raw = call_llm(messages, model=model, temp=temp)

    # Try parse JSON
    try:
        out = json.loads(raw)
    except Exception:
        repaired = repair_json(raw, model=model)
        out = json.loads(repaired)

    # Attach bboxes and compute initial confidence
    for f in out.get("fields", []):
        fval = f.get("value")
        f["source"] = get_bbox_for_value(fval, pages)
        # Compute default confidence placeholder
        source_score = 0.95  # assume digital text
        agree = 1.0           # self-consistency placeholder
        regex_ok = True       # validation to be applied in agent.py
        in_failed_rule = False
        f["confidence"] = combine_conf(source_score, agree, regex_ok, in_failed_rule)

    # Validate with Pydantic
    parsed = parse_extraction_result(out)

    return parsed.dict()
