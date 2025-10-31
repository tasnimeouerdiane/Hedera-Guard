# backend/agent_core/compliance.py
def check_risk_limits(summary):
    """
    Warn if any asset exceeds 50% allocation.
    """
    alerts = []
    for asset, alloc in summary.items():
        if alloc > 50:
            alerts.append(f"⚠️ {asset} allocation {alloc}% exceeds safe limit (50%)")
    return alerts
