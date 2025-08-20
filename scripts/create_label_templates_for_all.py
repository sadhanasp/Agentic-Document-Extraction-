# scripts/create_label_templates_for_all.py
"""
Creates label templates for all files in data/{invoices,medical_bills,prescriptions}
Run: python scripts/create_label_templates_for_all.py
"""
import os, json
from pathlib import Path

TEMPLATE_BY_TYPE = {
  "invoices": {
    "doc_type":"invoice",
    "fields":[
      {"name":"invoice_number","value":None},
      {"name":"invoice_date","value":None},
      {"name":"seller","value":None},
      {"name":"buyer","value":None},
      {"name":"total","value":None}
    ]
  },
  "medical_bills": {
    "doc_type":"medical_bill",
    "fields":[
      {"name":"hospital_name","value":None},
      {"name":"patient_name","value":None},
      {"name":"visit_date","value":None},
      {"name":"services","value":None},
      {"name":"total","value":None}
    ]
  },
  "prescriptions": {
    "doc_type":"prescription",
    "fields":[
      {"name":"patient_name","value":None},
      {"name":"doctor_name","value":None},
      {"name":"date","value":None},
      {"name":"medicines","value":None},
      {"name":"signature_present","value":None}
    ]
  }
}

def make_template(src_path:Path, out_dir:Path, group):
    base = src_path.stem
    template = {
        "doc_type": TEMPLATE_BY_TYPE[group]["doc_type"],
        "fields": TEMPLATE_BY_TYPE[group]["fields"],
        "overall_confidence": None,
        "qa": {}
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{base}.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(template, f, indent=2)
    print("Wrote", out)

def main():
    root = Path("data")
    out_dir = root / "labels"
    for group in ["invoices","medical_bills","prescriptions"]:
        gp = root / group
        if not gp.exists():
            print("Skipping (no folder):", gp)
            continue
        for p in gp.iterdir():
            if p.is_file() and p.suffix.lower() in {".pdf",".png",".jpg",".jpeg"}:
                make_template(p, out_dir, group)

if __name__ == "__main__":
    main()
