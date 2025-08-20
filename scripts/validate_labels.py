# scripts/validate_labels.py
import json
from pathlib import Path

# Define required fields for each doc type
REQUIRED_FIELDS = {
    "invoice": ["invoice_number", "invoice_date", "seller", "buyer", "total"],
    "medical_bill": ["bill_number", "visit_date", "hospital_name", "patient_name", "services", "total"],
    "prescription": ["prescription_id", "date", "doctor_name", "patient_name", "medicines", "signature_present"]
}

labels_dir = Path("data/labels")
if not labels_dir.exists():
    print("❌ No labels directory found")
    exit(1)

errors_found = False
for f in labels_dir.glob("*.json"):
    with open(f, encoding="utf-8") as fh:
        data = json.load(fh)

    doc_type = data.get("doc_type")
    required = REQUIRED_FIELDS.get(doc_type, [])

    missing = []
    for field in required:
        if not any(field == fld["name"] and fld.get("value") not in [None, ""] for fld in data.get("fields", [])):
            missing.append(field)

    if missing:
        print(f"⚠️ {f.name} ({doc_type}) is missing: {', '.join(missing)}")
        errors_found = True
    else:
        print(f"✅ {f.name} ({doc_type}) looks good")

if errors_found:
    print("\n❌ Some files are missing values. Please fix before commit.")
else:
    print("\n🎉 All label JSONs are valid and complete!")
