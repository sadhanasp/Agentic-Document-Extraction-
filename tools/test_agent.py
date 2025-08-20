import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.routing import detect_doc_type

# Plain text test
text = "Invoice from Seller Ltd. Total: 1000 INR"
print(detect_doc_type(text))  # should print: invoice

# OCR tokens test
tokens = [
    {"text": "Patient", "conf": 90, "bbox": [0,0,10,10], "page": 1},
    {"text": "Hospital", "conf": 85, "bbox": [10,10,50,50], "page": 1},
]
print(detect_doc_type(tokens))  # should print: medical_bill
