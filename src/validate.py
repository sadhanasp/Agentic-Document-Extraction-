# src/validate.py
from dateutil import parser
import re
from src.utils import normalize_amount

AMOUNT_RE = re.compile(r'[-+]?\d{1,3}(?:,\d{3})*(?:\.\d{1,2})?')

# -------------------------
# Helpers
# -------------------------
def parse_date(s):
    if not s:
        return None
    try:
        dt = parser.parse(s, dayfirst=False)
        return dt.date().isoformat()
    except Exception:
        return None

def parse_medicines(val):
    """Ensure medicines is a list, even if comma-separated string."""
    if not val:
        return []
    if isinstance(val, list):
        return val
    if isinstance(val, str):
        return [m.strip() for m in val.split(",") if m.strip()]
    return []

# -------------------------
# Invoice Validator
# -------------------------
def validate_invoice(extr):
    results = {"passed_rules": [], "failed_rules": [], "notes": []}

    # date fields
    for f in extr.get("fields", []):
        if "date" in f['name'].lower():
            if parse_date(f.get('value')):
                results['passed_rules'].append("date_format")
            else:
                results['failed_rules'].append("date_format")
                results['notes'].append(f"Invalid or missing date in field '{f['name']}'")

    # totals check (if line_items available)
    total = None
    for f in extr.get("fields", []):
        if f['name'].lower() == "total":
            total = normalize_amount(f.get('value'))

    if extr.get("line_items"):
        s = 0.0
        for row in extr['line_items']:
            a = normalize_amount(row.get('amount'))
            if a is not None:
                s += a
        if total is not None:
            if abs(s - total) > 0.02:
                results['failed_rules'].append("totals_mismatch")
                results['notes'].append(f"Sum of line items {s} does not match total {total}")
            else:
                results['passed_rules'].append("totals_match")

    return results

# -------------------------
# Medical Bill Validator
# -------------------------
def validate_medical_bill(extr):
    results = {"passed_rules": [], "failed_rules": [], "notes": []}

    for f in extr.get("fields", []):
        name = f['name'].lower()
        val = f.get('value')

        if name == "visit_date":
            if parse_date(val):
                results["passed_rules"].append("visit_date_format")
            else:
                results["failed_rules"].append("visit_date_format")
                results["notes"].append("Visit date is missing or invalid format.")

        if name == "hospital_name":
            if val:
                results["passed_rules"].append("hospital_name_present")
            else:
                results["failed_rules"].append("hospital_name_missing")
                results["notes"].append("Hospital name is missing.")

        if name == "bill_number":
            if val:
                results["passed_rules"].append("bill_number_present")
            else:
                results["failed_rules"].append("bill_number_missing")
                results["notes"].append("Bill number is missing.")

    return results

# -------------------------
# Prescription Validator
# -------------------------
def validate_prescription(extr):
    results = {"passed_rules": [], "failed_rules": [], "notes": []}

    for f in extr.get("fields", []):
        name = f['name'].lower()
        val = f.get('value')

        if name == "date":
            if parse_date(val):
                results["passed_rules"].append("date_format")
            else:
                results["failed_rules"].append("date_format")
                results["notes"].append("Prescription date is missing or invalid.")

        if name == "doctor_name":
            if val:
                results["passed_rules"].append("doctor_name_present")
            else:
                results["failed_rules"].append("doctor_name_missing")
                results["notes"].append("Doctor name is missing.")

        if name == "prescription_id":
            if val:
                results["passed_rules"].append("prescription_id_present")
            else:
                results["failed_rules"].append("prescription_id_missing")
                results["notes"].append("Prescription ID is missing.")

        if name == "medicines":
            meds = parse_medicines(val)
            if meds:
                results["passed_rules"].append("medicines_present")
            else:
                results["failed_rules"].append("no_medicines_listed")
                results["notes"].append("No medicines listed in prescription.")

    return results

# -------------------------
# Dispatcher
# -------------------------
def validate_by_type(extr):
    dt = extr.get("doc_type", "").lower()
    if dt == "invoice":
        return validate_invoice(extr)
    elif dt == "medical_bill":
        return validate_medical_bill(extr)
    elif dt == "prescription":
        return validate_prescription(extr)
    return {"passed_rules": [], "failed_rules": [], "notes": ["Unknown document type"]}
