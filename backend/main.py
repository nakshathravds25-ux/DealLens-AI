from fastapi import FastAPI, HTTPException, UploadFile, File, Form
import pandas as pd
import io

from backend.analysis import (
    analyse_financial_data,
    detect_risks
)

# Create FastAPI application
app = FastAPI(
    title="DealLens AI API",
    description="Business Due Diligence and Risk Intelligence API",
    version="1.1.0"
)


# =====================================================
# 1. ROOT ENDPOINT
# =====================================================

@app.get("/")
def home():
    return {
        "message": "Welcome to DealLens AI API",
        "status": "Running",
        "version": "1.1.0"
    }


# =====================================================
# 2. REQUIRED FINANCIAL DATA COLUMNS
# =====================================================

REQUIRED_COLUMNS = [
    "year",
    "revenue",
    "operating_expenses",
    "cost_of_goods_sold",
    "net_income",
    "current_assets",
    "current_liabilities",
    "total_debt",
    "operating_cash_flow"
]


# =====================================================
# 3. HELPER FUNCTION
# =====================================================

def process_financial_data(df, company_name=None):

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {missing_columns}"
        )

    # Keep only relevant columns and company information
    df = df.copy()

    # Assign company name
    if company_name:
        df["company"] = company_name

    elif "company" not in df.columns:
        df["company"] = "Unknown Company"

    # Convert numeric columns
    numeric_columns = [
        "year",
        "revenue",
        "operating_expenses",
        "cost_of_goods_sold",
        "net_income",
        "current_assets",
        "current_liabilities",
        "total_debt",
        "operating_cash_flow"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Check for invalid numeric data
    if df[numeric_columns].isnull().any().any():

        raise HTTPException(
            status_code=400,
            detail="Some financial columns contain missing or invalid values."
        )

    # At least two years required
    if len(df) < 2:

        raise HTTPException(
            status_code=400,
            detail="At least two years of financial data are required."
        )

    # Revenue must not be zero
    if (df["revenue"] == 0).any():

        raise HTTPException(
            status_code=400,
            detail="Revenue cannot be zero."
        )

    # Current liabilities must not be zero
    if (df["current_liabilities"] == 0).any():

        raise HTTPException(
            status_code=400,
            detail="Current liabilities cannot be zero."
        )

    # Sort chronologically
    df = df.sort_values("year").reset_index(drop=True)

    # Analyse financial data
    analysed_df = analyse_financial_data(df)

    # Detect risks
    risks = detect_risks(analysed_df)

    # Get latest financial record
    latest = analysed_df.iloc[-1]

    # Build response
    result = {
        "company": str(latest["company"]),
        "year": int(latest["year"]),
        "revenue": float(latest["revenue"]),
        "revenue_growth": round(
            float(latest["revenue_growth"]), 2
        ),
        "net_profit_margin": round(
            float(latest["net_profit_margin"]), 2
        ),
        "operating_margin": round(
            float(latest["operating_margin"]), 2
        ),
        "current_ratio": round(
            float(latest["current_ratio"]), 2
        ),
        "operating_cash_flow": float(
            latest["operating_cash_flow"]
        ),
        "risks": risks
    }

    return result, analysed_df


# =====================================================
# 4. EXISTING NORTHSTAR DEMO ENDPOINT
# =====================================================

@app.get("/financial-analysis")
def financial_analysis():

    try:

        df = pd.read_csv(
            "data/financial_data.csv"
        )

        result, _ = process_financial_data(df)

        return result

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Financial dataset not found"
        )


# =====================================================
# 5. NEW UPLOAD ENDPOINT
# =====================================================

@app.post("/financial-analysis/upload")
async def upload_financial_analysis(
    company_name: str = Form(...),
    file: UploadFile = File(...)
):

    try:

        # Check file extension
        if not file.filename.lower().endswith(".csv"):

            raise HTTPException(
                status_code=400,
                detail="Please upload a CSV file."
            )

        # Read uploaded CSV
        file_content = await file.read()

        df = pd.read_csv(
            io.BytesIO(file_content)
        )

        # Process financial data
        result, analysed_df = process_financial_data(
            df,
            company_name=company_name
        )

        # Add historical financial data
        historical_records = (
            analysed_df[
                [
                    "year",
                    "revenue",
                    "net_income",
                    "operating_cash_flow"
                ]
            ]
            .to_dict(orient="records")
        )

        result["historical_data"] = historical_records

        return result

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Unable to process financial CSV: {str(e)}"
        )