import pandas as pd
from .functions import analyze_portfolio_coach
import tempfile, uuid

def process_portfolio(file_path):
    """
    1️⃣ Read portfolio CSV/Excel
    2️⃣ Feed to AI coach
    3️⃣ Return structured coaching output
    """

    # Read CSV/Excel
    try:
        df = pd.read_csv(file_path)
    except:
        df = pd.read_excel(file_path)

    # Send to WellVia AI coach
    coaching_output = analyze_portfolio_coach(df)

    return coaching_output
