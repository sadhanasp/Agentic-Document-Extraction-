# src/utils.py
import os, json

def jdump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def normalize_amount(s):
    if s is None: return None
    if isinstance(s, (int,float)): return round(float(s),2)
    s = str(s).replace("₹","").replace("$","").replace(",","").strip()
    try:
        return round(float(s), 2)
    except:
        return None
