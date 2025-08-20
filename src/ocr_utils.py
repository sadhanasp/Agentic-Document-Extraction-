# src/ocr_utils.py
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import os

def ocr_file(filepath):
    """
    OCR a PDF or image file and return tokenized pages with optional bounding boxes.
    Returns:
        pages: List of dicts, each dict has:
            - page_num: int
            - tokens: list of {"text": str, "left": int, "top": int, "width": int, "height": int}
            - image: PIL.Image of page (for preview)
    """
    pages_output = []
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".pdf":
        pages = convert_from_path(filepath)
    else:
        img = Image.open(filepath)
        pages = [img]

    for i, page_img in enumerate(pages, start=1):
        # OCR with detailed bounding boxes
        ocr_data = pytesseract.image_to_data(page_img, output_type=pytesseract.Output.DICT)
        tokens = []
        n_boxes = len(ocr_data['text'])
        for j in range(n_boxes):
            text = ocr_data['text'][j].strip()
            if text:
                tokens.append({
                    "text": text,
                    "left": ocr_data['left'][j],
                    "top": ocr_data['top'][j],
                    "width": ocr_data['width'][j],
                    "height": ocr_data['height'][j],
                    "conf": float(ocr_data['conf'][j]) / 100.0  # normalized confidence 0.0–1.0
                })
        pages_output.append({
            "page_num": i,
            "tokens": tokens,
            "image": page_img  # for UI preview
        })

    return pages_output
