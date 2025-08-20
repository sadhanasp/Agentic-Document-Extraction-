# tools/test_routing.py
"""
Test document type detection using tokens from OCR.
Run from repo root:
    python -m tools.test_routing
"""

import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ocr import pdf_to_images, ocr_page
from src.routing import detect_doc_type

def main():
    sample_pdf = "data/invoices/sample-invoice.pdf"
    if not os.path.exists(sample_pdf):
        raise FileNotFoundError(f"Sample file not found: {sample_pdf}")

    pages = pdf_to_images(sample_pdf)
    tokens = ocr_page(pages[0])
    doc_type = detect_doc_type(tokens)

    print(f"[INFO] Detected document type: {doc_type}")

if __name__ == "__main__":
    main()
