# scripts/bulk_create_labels.py
"""
CSV format: each row must have at least 'file' column (filename or relative path).
Optional 'doc_type' column (invoice|medical_bill|prescription). Additional columns should
match the field names you want to set (e.g., invoice_number, invoice_date, seller, buyer, total, hospital_name, patient_name, etc.)

Example usage:
python scripts/bulk_create_labels.py labels_input.csv
"""
import csv, json, sys
from pathlib import Path

TEMPLATE_BY_TYPE = {
    "invoice": {
        "doc_type": "invoice",
        "fields": ["invoice_number","invoice_date","seller","buyer","total"]
    },
    "medical_bill": {
        "doc_type": "medical_bill",
        "fields": ["bill_number","visit_date","hospital_name","patient_name","services","total"]
    },
    "prescription": {
        "doc_type": "prescription",
        "fields": ["prescription_id","date","doctor_name","patient_name","medicines","signature_present"]
    }
}

if len(sys.argv) < 2:
    print("Usage: python scripts/bulk_create_labels.py <csv_file>")
    sys.exit(1)

csv_path = Path(sys.argv[1])
if not csv_path.exists():
    print("CSV file not found:", csv_path)
    sys.exit(1)

labels_dir = Path("data/labels")
labels_dir.mkdir(parents=True, exist_ok=True)

# utility to find matching source file under data/
def find_source_file(basename):
    # search in data subfolders for a file whose stem == basename
    for p in Path("data").rglob("*"):
        if p.is_file() and p.stem == basename:
            return p
    return None

with open(csv_path, newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    rows = list(reader)
    if not rows:
        print("CSV is empty or header missing.")
        sys.exit(1)

    for r in rows:
        file_col = r.get("file", "").strip()
        if not file_col:
            print("Skipping row without 'file' value:", r)
            continue
        # determine base name
        base = Path(file_col).stem
        # find actual source file in data/ (optional but helpful)
        src = find_source_file(base)
        if not src:
            print(f"Warning: source file for '{file_col}' not found under data/. Will still create label {base}.json")
        doc_type = (r.get("doc_type") or "invoice").strip().lower()
        if doc_type not in TEMPLATE_BY_TYPE:
            print(f"Unknown doc_type '{doc_type}' for {file_col}. Defaulting to 'invoice'.")
            doc_type = "invoice"
        fields_def = TEMPLATE_BY_TYPE[doc_type]["fields"]
        # build label structure
        label = {
            "doc_type": TEMPLATE_BY_TYPE[doc_type]["doc_type"],
            "fields": [],
            "overall_confidence": 1.0,
            "qa": {"notes": "auto-generated from CSV"}
        }
        for fname in fields_def:
            val = r.get(fname, "").strip() if r.get(fname) is not None else ""
            if val == "":
                val = None
            label["fields"].append({"name": fname, "value": val})
        out_path = labels_dir / f"{base}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(label, f, indent=2, ensure_ascii=False)
        print("Wrote", out_path)
print("Done: created labels from CSV.")
