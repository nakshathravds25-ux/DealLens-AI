
import pandas as pd

from backend.analysis import (
    analyse_financial_data,
    detect_risks
)

# Load financial dataset
df = pd.read_csv("data/financial_data.csv")

# Calculate financial metrics
analysed_df = analyse_financial_data(df)

# Detect risks
risks = detect_risks(analysed_df)

print("\n===== FINANCIAL ANALYSIS =====\n")

print(
    analysed_df[
        [
            "year",
            "revenue_growth",
            "expense_growth",
            "net_profit_margin",
            "operating_margin",
            "current_ratio",
            "debt_to_revenue"
        ]
    ].round(2).to_string(index=False)
)

print("\n===== POTENTIAL RISK INDICATORS =====\n")

for risk in risks:
    print("Risk:", risk["risk"])
    print("Severity:", risk["severity"])
    print("Observation:", risk["observation"])
    print("-" * 50)
