# scripts/ocr_all.py
from src.ocr import process_file
import pathlib

folders = ["data/invoices","data/medical_bills","data/prescriptions"]
for folder in folders:
    for p in pathlib.Path(folder).iterdir():
        if p.suffix.lower() in {".pdf",".png",".jpg",".jpeg"}:
            print("Processing", p)
            process_file(str(p), out_prefix="outputs/json")
