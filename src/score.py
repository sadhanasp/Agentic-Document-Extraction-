def combine_conf(source_score, agree, regex_ok, in_failed_rule):
    validity = 0.05 if regex_ok else -0.05
    rule_imp = -0.10 if in_failed_rule else 0.0
    c = 0.55*source_score + 0.35*agree + 0.10 + validity + rule_imp
    return max(0.0, min(1.0, c))

def overall(fields, weights=None):
    if not fields: return 0.0
    total, wsum = 0.0, 0.0
    for f in fields:
        w = 1.0
        if f["name"].lower() in {"total","invoice_number","patient_name","date"}:
            w = 1.3
        total += w * (f.get("confidence") or 0)
        wsum += w
    return round(total / wsum, 3)
