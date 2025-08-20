# scripts/create_label_template.py
import json, sys, os

if len(sys.argv) < 2:
    print("Usage: python scripts/create_label_template.py <input_file> [key=value ...]")
    sys.exit(1)

fn = sys.argv[1]
base = os.path.splitext(os.path.basename(fn))[0]

# default invoice fields
template = {
    "doc_type": "invoice",   # can change manually or add as arg
    "fields": [
        {"name": "invoice_number", "value": None},
        {"name": "invoice_date", "value": None},
        {"name": "seller", "value": None},
        {"name": "buyer", "value": None},
        {"name": "total", "value": None}
    ],
    "overall_confidence": None,
    "qa": {}
}

# parse key=value pairs from command line
for arg in sys.argv[2:]:
    if "=" in arg:
        key, val = arg.split("=", 1)
        for f in template["fields"]:
            if f["name"] == key:
                f["value"] = val

template["overall_confidence"] = 1.0

os.makedirs("data/labels", exist_ok=True)
outpath = f"data/labels/{base}.json"
with open(outpath, "w") as f:
    json.dump(template, f, indent=2)

print(f"Wrote {outpath}")
