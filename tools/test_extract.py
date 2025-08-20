# tools/test_extract.py
import sys, os, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ocr import pdf_to_images, ocr_page
from src.routing import detect_doc_type
from src.extract import extract_with_llm

def main():
    pdf_path = "data/invoices/sample-invoice.pdf"
    pages = []
    for pno, img in enumerate(pdf_to_images(pdf_path), start=1):
        tokens = ocr_page(img)
        for t in tokens:
            t["left"], t["top"], t["width"], t["height"] = t["bbox"][0], t["bbox"][1], t["bbox"][2]-t["bbox"][0], t["bbox"][3]-t["bbox"][1]
        pages.append({"page_num": pno, "tokens": tokens})

    doc_type = detect_doc_type(pages[0]["tokens"])
    print(f"[INFO] Detected doc_type: {doc_type}")

    result = extract_with_llm(doc_type, pages)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
