from src.validate import validate_by_type

dummy_invoice = {
    "doc_type": "invoice",
    "fields": [
        {"name": "invoice_number", "value": "INV-101"},
        {"name": "invoice_date", "value": "2050-01-01"},
        {"name": "total", "value": "500"}
    ],
    "line_items": [{"amount": "200"}, {"amount": "300"}]
}

print("Invoice QA:", validate_by_type(dummy_invoice))


dummy_bill = {
    "doc_type": "medical_bill",
    "fields": [
        {"name": "bill_number", "value": ""},
        {"name": "visit_date", "value": "12/12/2030"},
        {"name": "hospital_name", "value": ""}
    ]
}

print("Medical Bill QA:", validate_by_type(dummy_bill))


dummy_rx = {
    "doc_type": "prescription",
    "fields": [
        {"name": "prescription_id", "value": None},
        {"name": "date", "value": "bad-date"},
        {"name": "doctor_name", "value": ""},
        {"name": "medicines", "value": []}
    ]
}

print("Prescription QA:", validate_by_type(dummy_rx))
