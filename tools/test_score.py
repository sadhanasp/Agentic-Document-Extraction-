from src.score import combine_conf, overall

# Example fields with source confidence, self-consistency agreement, regex/validation
fields = [
    {
        "name": "total",
        # OCR/digital source score
        "confidence": combine_conf(source_score=0.82, agree=0.67, regex_ok=True, in_failed_rule=False)
    },
    {
        "name": "invoice_number",
        "confidence": combine_conf(source_score=0.90, agree=1.0, regex_ok=True, in_failed_rule=False)
    },
    {
        "name": "date",
        "confidence": combine_conf(source_score=0.95, agree=0.33, regex_ok=False, in_failed_rule=True)
    }
]

# Compute overall confidence
overall_conf = overall(fields)

# Print results
for f in fields:
    print(f"Field: {f['name']}, Confidence: {f['confidence']:.2f}")

print(f"Overall Confidence: {overall_conf:.2f}")
