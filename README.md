
# DealLens AI

**Business Due Diligence & Risk Intelligence Prototype**

DealLens AI is a prototype that helps review a company’s financial performance, identify potential financial warning indicators, and generate a due diligence report. It combines financial analysis, rule-based risk screening, and document question answering.

> **Disclaimer:** DealLens AI is a demonstration and educational prototype. Its sample company and financial data are fictional. Risk indicators are screening signals, not definitive evidence of financial distress. The project is not financial, investment, legal, or accounting advice.

## Features

- **Financial Analysis:** Upload a financial CSV and calculate key metrics such as revenue growth, net profit margin, operating margin, current ratio, and operating cash flow.
- **Risk Intelligence:** Identify rule-based warning indicators, including operating expense growth, declining profitability, negative operating cash flow, and increasing debt burden.
- **Document Intelligence:** Ask questions about an uploaded document and retrieve answers with source-page references.
- **PDF Reporting:** Generate a downloadable report containing financial analysis and risk findings, with document intelligence findings when available.

## Tech Stack

- Python
- FastAPI
- Streamlit
- Pandas
- SQLite
- PDF generation and document-processing libraries

## Project Structure

```text
DealLens-AI/
├── ai/
│   └── document_qa.py
├── backend/
│   ├── analysis.py
│   ├── database.py
│   ├── main.py
│   └── report.py
├── data/
│   └── financial_data.csv
├── frontend/
│   └── app.py
├── generate_data.py
├── requirements.txt
├── test_analysis.py
├── test_document_qa.py
└── .gitignore
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/nakshathravds25-ux/DealLens-AI.git
cd DealLens-AI
```

### 2. Create and activate a virtual environment

On Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

Start the FastAPI backend in one terminal:

```bash
python -m uvicorn backend.main:app --reload
```

Start the Streamlit frontend in another terminal:

```bash
python -m streamlit run frontend/app.py
```

## Sample Data

The repository includes fictional demonstration financial data. You can use it to explore the financial analysis and risk screening features.

## Limitations

- Risk indicators are rule-based and should not be treated as a complete financial assessment.
- Document answers depend on the content and quality of the uploaded document.
- The project is a prototype and has not been validated for real-world investment or lending decisions.
- Sample company and financial data are synthetic.

## Author

**Nakshathra V.**

[GitHub Profile](https://github.com/nakshathravds25-ux)
