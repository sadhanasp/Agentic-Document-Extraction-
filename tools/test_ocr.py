# tools/test_ocr.py
from src.ocr import pdf_to_images, ocr_page, save_tokens
imgs = pdf_to_images("data/invoices/sample-invoice.pdf")
if not imgs:
    raise SystemExit("No pages produced: check Poppler / pdf2image.")
tokens = ocr_page(imgs[0])
print("First 10 tokens:")
for t in tokens[:10]:
    print(t)
save_tokens(tokens, "outputs/json/sample-invoice_tokens.json")
print("Saved to outputs/json/sample-invoice_tokens.json")
