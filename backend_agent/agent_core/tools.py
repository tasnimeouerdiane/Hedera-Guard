# backend/agent_core/tools.py
import pandas as pd

def portfolio_summary(df):
    """
    Returns dict of asset allocations.
    """
    if "Asset" in df.columns and "Allocation" in df.columns:
        return df.groupby("Asset")["Allocation"].sum().to_dict()
    else:
        return {"Unknown": 100}
