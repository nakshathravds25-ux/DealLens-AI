
import pandas as pd


def analyse_financial_data(df):

    # Sort data chronologically
    df = df.sort_values("year").copy()

    # 1. Revenue growth
    df["revenue_growth"] = (
        df["revenue"].pct_change() * 100
    )

    # 2. Expense growth
    df["expense_growth"] = (
        df["operating_expenses"].pct_change() * 100
    )

    # 3. Net profit margin
    df["net_profit_margin"] = (
        df["net_income"] / df["revenue"] * 100
    )

    # 4. Operating profit margin
    df["operating_profit"] = (
        df["revenue"]
        - df["cost_of_goods_sold"]
        - df["operating_expenses"]
    )

    df["operating_margin"] = (
        df["operating_profit"] / df["revenue"] * 100
    )

    # 5. Current ratio
    df["current_ratio"] = (
        df["current_assets"] / df["current_liabilities"]
    )

    # 6. Debt-to-revenue ratio
    df["debt_to_revenue"] = (
        df["total_debt"] / df["revenue"]
    )

    return df


def detect_risks(df):

    latest = df.iloc[-1]
    previous = df.iloc[-2]

    risks = []

    # Risk 1: Expenses growing faster than revenue
    if (
        latest["expense_growth"] > latest["revenue_growth"]
        and latest["expense_growth"] > 0
    ):
        risks.append({
            "risk": "Operating expense growth",
            "severity": "High",
            "observation": (
                f"Operating expenses grew by "
                f"{latest['expense_growth']:.1f}%, "
                f"compared with revenue growth of "
                f"{latest['revenue_growth']:.1f}%."
            )
        })

    # Risk 2: Declining profit margin
    if latest["net_profit_margin"] < previous["net_profit_margin"]:
        risks.append({
            "risk": "Declining profitability",
            "severity": "High",
            "observation": (
                f"Net profit margin declined from "
                f"{previous['net_profit_margin']:.2f}% to "
                f"{latest['net_profit_margin']:.2f}%."
            )
        })

    # Risk 3: Negative operating cash flow
    if latest["operating_cash_flow"] < 0:
        risks.append({
            "risk": "Negative operating cash flow",
            "severity": "High",
            "observation": (
                "The company recorded negative operating "
                "cash flow in the latest year."
            )
        })

    # Risk 4: Increasing debt relative to revenue
    if latest["debt_to_revenue"] > previous["debt_to_revenue"]:
        risks.append({
            "risk": "Increasing debt burden",
            "severity": "Medium",
            "observation": (
                "Debt relative to revenue increased "
                "compared with the previous year."
            )
        })

    # Risk 5: Weak short-term liquidity
    if latest["current_ratio"] < 1:
        risks.append({
            "risk": "Liquidity concern",
            "severity": "High",
            "observation": (
                f"Current ratio is "
                f"{latest['current_ratio']:.2f}, "
                "below 1.0."
            )
        })

    return risks
