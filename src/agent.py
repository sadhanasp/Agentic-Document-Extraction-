# src/agent.py
import os, json
from src.ocr_utils import ocr_file
from src.routing import detect_doc_type
from src.validate import validate_by_type
from src.score import combine_conf, overall
from src.extract import extract_with_llm

def process_file_pipeline(filepath, use_llm=True):
    """
    Full pipeline: OCR → Routing → LLM Extraction → Validation → Confidence
    """
    # Step 1: OCR
    pages = ocr_file(filepath)
    text = " ".join([t["text"] for p in pages for t in p.get("tokens", [])])

    # Step 2: Routing (mock-safe)
    doc_type = detect_doc_type(text)

    # Step 3: Extraction
    if use_llm and os.getenv("MOCK_LLM") != "1":
        extracted_data = extract_with_llm(doc_type, pages)
    else:
        # MOCK extraction for testing
        if doc_type == "invoice":
            extracted_data = {
                "doc_type": "invoice",
                "fields": [
                    {"name": "invoice_number", "value": "INV-MOCK"},
                    {"name": "invoice_date", "value": "2025-01-01"},
                    {"name": "seller", "value": "Seller Ltd"},
                    {"name": "buyer", "value": "Buyer Name"},
                    {"name": "total", "value": "1000.00"},
                ],
                "qa": {}
            }
        elif doc_type == "medical_bill":
            extracted_data = {
                "doc_type": "medical_bill",
                "fields": [
                    {"name": "bill_number", "value": "MB-MOCK"},
                    {"name": "hospital_name", "value": "City Hospital"},
                    {"name": "patient_name", "value": "John Doe"},
                    {"name": "visit_date", "value": "2025-08-20"},
                ],
                "qa": {}
            }
        elif doc_type == "prescription":
            extracted_data = {
                "doc_type": "prescription",
                "fields": [
                    {"name": "prescription_id", "value": "RX-MOCK"},
                    {"name": "doctor_name", "value": "Dr. Smith"},
                    {"name": "patient_name", "value": "John Doe"},
                    {"name": "date", "value": "2025-08-20"},
                    {"name": "medicines", "value": "Paracetamol, Ibuprofen"},
                ],
                "qa": {}
            }

    fields = extracted_data.get("fields", [])

    # Step 4: Validation
    validation = validate_by_type({"doc_type": doc_type, "fields": fields})
    failed_rules = validation.get("failed_rules", [])

    # Step 5: Compute per-field confidence (mock-safe)
    for f in fields:
        value_text = str(f.get("value", "")).strip().lower()
        token_confs = []
        for page in pages:
            for t in page.get("tokens", []):
                token_text = str(t.get("text", "")).lower()
                if value_text and value_text in token_text:
                    token_confs.append(t.get("conf", 0.5))
        source_score = sum(token_confs)/len(token_confs) if token_confs else 0.5

        agree = 1.0
        regex_ok = f["name"] not in failed_rules
        in_failed_rule = f["name"] in failed_rules
        f["confidence"] = combine_conf(source_score, agree, regex_ok, in_failed_rule)

    # Step 6: Overall confidence
    overall_conf = overall(fields)

    return {
        "doc_type": doc_type,
        "fields": fields,
        "overall_confidence": overall_conf,
        "qa": validation
    }

