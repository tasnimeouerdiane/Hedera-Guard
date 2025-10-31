
# backend/models/risk_model.py
def risk_score(summary):
    max_alloc = max(summary.values()) if summary else 0
    if max_alloc > 50:
        return "HIGH"
    elif max_alloc > 30:
        return "MEDIUM"
    return "LOW"
