# scripts/autofill_labels.py
"""
Quick heuristic filler for label JSONs using OCR text.
Run: python scripts/autofill_labels.py
Review labels after running.
"""
import json, re
from pathlib import Path
from pdf2image import convert_from_path
import pytesseract, cv2, numpy as np
from pytesseract import Output

AMOUNT_RE = re.compile(r'[-+]?\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?')

def text_from_image(img):
    img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    data = pytesseract.image_to_string(img_cv)
    return data

def autofill_one(doc_path, label_path):
    imgs = []
    if doc_path.suffix.lower() == ".pdf":
        imgs = convert_from_path(str(doc_path), dpi=300)
    else:
        from PIL import Image
        imgs = [Image.open(doc_path).convert("RGB")]
    combined_text = " ".join([text_from_image(i) for i in imgs])
    # heuristics:
    invoice_no = re.search(r'(?:invoice\s*(?:no|#|number)[:\s]*)([A-Za-z0-9\-\/]+)', combined_text, re.IGNORECASE)
    date = re.search(r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})', combined_text)
    total = re.search(r'(?:total(?:\s+amount)?[:\s]*)([₹$]?\s*[\d,]+\.\d{2})', combined_text, re.IGNORECASE)
    if label_path.exists():
        lab = json.loads(label_path.read_text(encoding="utf-8"))
        for f in lab.get("fields", []):
            if "invoice_number" in f["name"] and invoice_no:
                f["value"] = invoice_no.group(1)
            if "date" in f["name"] and date:
                f["value"] = date.group(1)
            if "total" in f["name"] and total:
                f["value"] = total.group(1).replace("₹","").replace("$","").replace(",","").strip()
        label_path.write_text(json.dumps(lab, indent=2), encoding="utf-8")
        print("Updated", label_path)

def main():
    root = Path("data")
    for group in ["invoices","medical_bills","prescriptions"]:
        gp = root / group
        labdir = root / "labels"
        for p in gp.iterdir():
            if p.suffix.lower() in {".pdf",".png",".jpg"}:
                label = labdir / f"{p.stem}.json"
                if label.exists():
                    print("Autofilling", label)
                    autofill_one(p, label)

if __name__ == "__main__":
    main()
