# src/pdf_text.py
import pdfplumber

def extract_text_and_bbox(pdf_path):
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, p in enumerate(pdf.pages):
            words = p.extract_words()  # x0,y0,x1,y1,string
            tokens = []
            for w in words:
                tokens.append({
                    "text": w.get("text"),
                    "left": int(w.get("x0")),
                    "top": int(w.get("top")),
                    "width": int(w.get("x1") - w.get("x0")),
                    "height": int(w.get("bottom") - w.get("top")),
                    "conf": 1.0
                })
            pages.append({"page_num": i+1, "tokens": tokens})
    return pages
