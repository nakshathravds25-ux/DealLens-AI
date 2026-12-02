
import pandas as pd
from pathlib import Path

# Fictional company financial data
# All monetary values are in INR crore.

data = [
    {
        "company": "Northstar Components Pvt Ltd",
        "year": 2022,
        "revenue": 8.0,
        "cost_of_goods_sold": 4.4,
        "operating_expenses": 2.2,
        "net_income": 0.85,
        "operating_cash_flow": 1.1,
        "total_debt": 2.0,
        "current_assets": 3.5,
        "current_liabilities": 2.0
    },
    {
        "company": "Northstar Components Pvt Ltd",
        "year": 2023,
        "revenue": 9.0,
        "cost_of_goods_sold": 5.0,
        "operating_expenses": 2.5,
        "net_income": 0.90,
        "operating_cash_flow": 0.9,
        "total_debt": 2.5,
        "current_assets": 3.8,
        "current_liabilities": 2.3
    },
    {
        "company": "Northstar Components Pvt Ltd",
        "year": 2024,
        "revenue": 10.2,
        "cost_of_goods_sold": 5.9,
        "operating_expenses": 3.0,
        "net_income": 0.75,
        "operating_cash_flow": 0.5,
        "total_debt": 3.2,
        "current_assets": 3.9,
        "current_liabilities": 2.8
    },
    {
        "company": "Northstar Components Pvt Ltd",
        "year": 2025,
        "revenue": 11.5,
        "cost_of_goods_sold": 6.9,
        "operating_expenses": 3.8,
        "net_income": 0.45,
        "operating_cash_flow": -0.2,
        "total_debt": 4.5,
        "current_assets": 3.7,
        "current_liabilities": 3.5
    }
]

df = pd.DataFrame(data)

# Create output folder if it doesn't exist
output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

# Save dataset
output_path = output_dir / "financial_data.csv"
df.to_csv(output_path, index=False)

print("Financial dataset generated successfully!")
print("\nDataset preview:")
print(df.to_string(index=False))

print(f"\nSaved to: {output_path}")
