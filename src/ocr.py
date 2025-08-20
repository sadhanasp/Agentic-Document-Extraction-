from pdf2image import convert_from_path
import pytesseract, cv2, numpy as np
from pytesseract import Output
import json, os

def pdf_to_images(pdf_path, dpi=300):
    return convert_from_path(pdf_path, dpi=dpi)

def ocr_page(pil_img):
    img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    data = pytesseract.image_to_data(img, output_type=Output.DICT)
    tokens = []
    for i, text in enumerate(data["text"]):
        if text.strip():
            tokens.append({
                "text": text,
                "conf": data["conf"][i],
                "bbox": [
                    data["left"][i],
                    data["top"][i],
                    data["left"][i] + data["width"][i],
                    data["top"][i] + data["height"][i],
                ],
            })
    return tokens

def save_tokens(tokens, outpath):
    dirpath = os.path.dirname(outpath)
    if dirpath:
        os.makedirs(dirpath, exist_ok=True)
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(tokens, f, ensure_ascii=False, indent=2)
