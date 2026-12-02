

# DealLens AI — Business Due Diligence & Risk Intelligence

DealLens AI is a full-stack prototype for exploring company financial performance and identifying potential financial risk indicators. It combines a Streamlit dashboard with a FastAPI backend and includes CSV analysis, PDF document evidence retrieval, and downloadable due diligence reports.

> **Note:** This is a demonstration project. The included company and financial dataset are synthetic and fictional. Risk indicators are screening signals, not proof of financial distress or investment advice.

## Live Demo

- **Streamlit App:** https://deallens-ai-nb94nzyh2at72yqynkanapp.streamlit.app/
- **Backend API:** https://deallens-ai-cnco.onrender.com
- **API Documentation:** https://deallens-ai-cnco.onrender.com/docs
- **GitHub Repository:** https://github.com/nakshathravds25-ux/DealLens-AI

## Features

### Financial Analysis
- Displays financial indicators such as revenue, revenue growth, net profit margin, operating margin, and current ratio.
- Visualizes historical financial performance using charts.
- Supports uploading a financial CSV for analysis through the backend API.

### Risk Intelligence
- Displays rule-based financial risk indicators.
- Includes indicators related to operating expense growth, declining profitability, negative operating cash flow, and increasing debt burden.
- Shows risk severity and supporting observations.

### Document Intelligence
- Accepts text-based PDF reports.
- Extracts document text and divides it into chunks.
- Retrieves relevant evidence in response to user questions.
- Displays supporting source text and page information.

### Due Diligence Report
- Generates a downloadable PDF report containing financial analysis, risk findings, and available document intelligence results.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | Streamlit, Plotly |
| Backend API | FastAPI |
| Data processing | Python, Pandas |
| PDF processing | PyPDF, ReportLab |
| HTTP communication | Requests |
| Deployment | Streamlit Community Cloud, Render |

## Architecture

1. The user interacts with the Streamlit frontend.
2. The frontend sends financial-analysis requests and uploaded CSV data to the FastAPI backend.
3. The backend returns financial analysis and risk indicators.
4. The frontend presents the results and generates downloadable PDF reports.
5. PDF document intelligence runs in the application to extract text and retrieve relevant evidence.

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/nakshathravds25-ux/DealLens-AI.git
cd DealLens-AI
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI backend

From the repository root:

```bash
uvicorn backend.main:app --reload
```

The backend will be available at:

- API: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

### 5. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

The Streamlit app will open in your browser.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Backend health/home endpoint |
| `GET` | `/financial-analysis` | Retrieve financial analysis |
| `POST` | `/financial-analysis/upload` | Upload and analyze financial CSV data |

See the interactive [API documentation](https://deallens-ai-cnco.onrender.com/docs) for request and response details.

## Project Structure

```text
DealLens-AI/
├── ai/
│   └── document_qa.py
├── backend/
│   ├── main.py
│   └── report.py
├── frontend/
│   └── app.py
├── data/
│   └── financial_data.csv
├── requirements.txt
└── README.md
```

## Limitations

- The included company data is synthetic and intended for demonstration.
- Risk indicators are rule-based and should not be interpreted as definitive financial conclusions.
- Document answers depend on the content and quality of the uploaded PDF and may not always fully address a question.
- Scanned PDFs may not yield extractable text.
- The prototype is not intended for real investment, legal, accounting, or financial decision-making.

## Disclaimer

DealLens AI is an educational and demonstration prototype. It does not provide investment, legal, accounting, or financial advice. Always verify results against original source documents and consult qualified professionals for real-world decisions.

## Author

**Nakshathra V.**  
MSc Data Science & Bio-AI  
Digital University Kerala

