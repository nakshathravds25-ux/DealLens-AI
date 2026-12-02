import io
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

import sys
from pathlib import Path

# Add the repository root to Python's import path for Streamlit Cloud.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai.document_qa import (
    extract_pdf_text,
    create_chunks,
    answer_question
)

from backend.report import generate_due_diligence_report


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="DealLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "https://deallens-ai-cnco.onrender.com"


# =====================================================
# 2. CUSTOM STYLING
# =====================================================

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}

.block-container {
    padding-top: 2rem;
}

div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("🔍 DealLens AI")

st.sidebar.caption(
    "Business Due Diligence & Risk Intelligence"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Company Overview",
        "Financial Analysis",
        "Risk Intelligence",
        "Document Intelligence"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("Company Data")

company_name = st.sidebar.text_input(
    "Company name",
    value="Northstar Components Pvt Ltd"
)

financial_csv = st.sidebar.file_uploader(
    "Upload financial CSV",
    type=["csv"],
    key="financial_csv"
)

analyze_upload = st.sidebar.button(
    "Analyze Uploaded Company",
    disabled=financial_csv is None or not company_name.strip()
)

st.sidebar.caption("Prototype v1.1")


# =====================================================
# 4. BACKEND CONNECTION
# =====================================================

@st.cache_data(ttl=30)
def get_financial_analysis():
    response = requests.get(
        f"{API_URL}/financial-analysis",
        timeout=30
    )

    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def get_historical_data():
    return pd.read_csv("data/financial_data.csv")


# Store uploaded analysis between Streamlit reruns.
if "uploaded_analysis" not in st.session_state:
    st.session_state["uploaded_analysis"] = None

if "uploaded_historical" not in st.session_state:
    st.session_state["uploaded_historical"] = None


# Send uploaded CSV to FastAPI when the user clicks the button.
if analyze_upload and financial_csv is not None:
    try:
        with st.spinner("Analyzing uploaded financial data..."):
            response = requests.post(
                f"{API_URL}/financial-analysis/upload",
                data={
                    "company_name": company_name.strip()
                },
                files={
                    "file": (
                        financial_csv.name,
                        financial_csv.getvalue(),
                        "text/csv"
                    )
                },
                timeout=30
            )

            response.raise_for_status()
            uploaded_result = response.json()

            st.session_state["uploaded_analysis"] = uploaded_result

            st.session_state["uploaded_historical"] = pd.DataFrame(
                uploaded_result["historical_data"]
            )

            # Clear previous company-specific findings and report.
            st.session_state.pop("latest_qa_result", None)
            st.session_state.pop("generated_report", None)

            st.success(
                f"Successfully analyzed {uploaded_result['company']}."
            )

    except requests.exceptions.RequestException as e:
        st.error("Unable to analyze the uploaded financial CSV.")
        st.exception(e)

    except Exception as e:
        st.error("An unexpected error occurred while processing the CSV.")
        st.exception(e)


# Use uploaded results if available; otherwise use the demo data.
try:
    if st.session_state["uploaded_analysis"] is not None:
        analysis = st.session_state["uploaded_analysis"]
        historical = st.session_state["uploaded_historical"]
    else:
        analysis = get_financial_analysis()
        historical = get_historical_data()

except requests.exceptions.RequestException as e:
    st.error("Cannot connect to DealLens backend.")
    st.exception(e)
    st.stop()

except Exception as e:
    st.error("An unexpected application error occurred.")
    st.exception(e)
    st.stop()


# =====================================================
# 5. COMPANY OVERVIEW
# =====================================================

if page == "Company Overview":

    st.title("Company Intelligence Dashboard")

    st.write(
        "Financial overview and business performance "
        "of the selected company."
    )

    st.subheader(analysis["company"])

    st.caption(
        f"Financial Year: {analysis['year']} | "
        "Currency: INR Crore"
    )

    # KPI cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Revenue",
        f"₹{analysis['revenue']:.2f} Cr",
        f"{analysis['revenue_growth']:.2f}%"
    )

    col2.metric(
        "Net Profit Margin",
        f"{analysis['net_profit_margin']:.2f}%"
    )

    col3.metric(
        "Operating Margin",
        f"{analysis['operating_margin']:.2f}%"
    )

    col4.metric(
        "Current Ratio",
        f"{analysis['current_ratio']:.2f}"
    )

    st.divider()

    # Revenue and profit chart
    st.subheader("Financial Performance")

    fig = px.line(
        historical,
        x="year",
        y=["revenue", "net_income"],
        markers=True,
        title="Revenue and Net Income Trends",
        labels={
            "year": "Financial Year",
            "value": "Amount (INR Crore)",
            "variable": "Metric"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Business summary
    st.subheader("Business Overview")

    latest = historical.iloc[-1]
    previous = historical.iloc[-2]

    if latest["net_income"] < previous["net_income"]:
        st.warning(
            "Net income declined compared with the previous year."
        )

    if latest["operating_cash_flow"] < 0:
        st.error(
            "Negative operating cash flow detected."
        )

    if st.session_state["uploaded_analysis"] is None:
        st.info(
            "Showing Northstar's synthetic demonstration data. "
            "Upload a company's financial CSV from the sidebar "
            "to analyze it."
        )
    else:
        st.info(
            f"Analysis is based on the financial CSV uploaded "
            f"for {analysis['company']}."
        )


# =====================================================
# 6. FINANCIAL ANALYSIS
# =====================================================

elif page == "Financial Analysis":

    st.title("Financial Analysis")

    st.write(
        "Historical financial performance "
        "and key business indicators."
    )

    # Historical data table
    st.subheader("Historical Financial Data")

    st.dataframe(
        historical,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Revenue chart
    st.subheader("Revenue Trend")

    fig = px.bar(
        historical,
        x="year",
        y="revenue",
        title="Annual Revenue (INR Crore)",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Profitability chart
    st.subheader("Profitability Trend")

    historical_analysis = historical.copy()

    historical_analysis["profit_margin"] = (
        historical_analysis["net_income"]
        / historical_analysis["revenue"] * 100
    )

    fig = px.line(
        historical_analysis,
        x="year",
        y="profit_margin",
        markers=True,
        title="Net Profit Margin (%)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Cash flow chart
    st.subheader("Operating Cash Flow")

    fig = px.bar(
        historical,
        x="year",
        y="operating_cash_flow",
        title="Annual Operating Cash Flow (INR Crore)",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# 7. RISK INTELLIGENCE
# =====================================================

elif page == "Risk Intelligence":

    st.title("Risk Intelligence Centre")

    st.write(
        "Potential financial warning indicators "
        "identified by DealLens."
    )

    risks = analysis["risks"]

    st.metric(
        "Total Risk Indicators",
        len(risks)
    )

    st.divider()

    if risks:
        for risk in risks:

            if risk["severity"] == "High":
                st.error(
                    f"🔴 {risk['risk']}"
                )
            else:
                st.warning(
                    f"🟠 {risk['risk']}"
                )

            st.write(
                risk["observation"]
            )

            st.caption(
                f"Severity: {risk['severity']}"
            )

            st.divider()

    else:
        st.success(
            "No risk indicators identified."
        )

    st.subheader("Risk Assessment Summary")

    high_risks = sum(
        1 for risk in risks
        if risk["severity"] == "High"
    )

    medium_risks = sum(
        1 for risk in risks
        if risk["severity"] == "Medium"
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "High Severity Indicators",
        high_risks
    )

    col2.metric(
        "Medium Severity Indicators",
        medium_risks
    )

    st.caption(
        "Risk indicators are rule-based screening signals, "
        "not definitive evidence of financial distress."
    )


# =====================================================
# 8. DOCUMENT INTELLIGENCE
# =====================================================

elif page == "Document Intelligence":

    st.title("AI Document Intelligence")

    st.write(
        "Upload company reports and retrieve relevant "
        "evidence using document search."
    )

    st.info(
        "Upload a text-based PDF annual report "
        "or financial document."
    )

    uploaded_file = st.file_uploader(
        "Upload Company Report",
        type=["pdf"],
        key="company_report_pdf"
    )

    if uploaded_file is not None:

        try:
            # Convert uploaded file into a readable PDF stream.
            pdf_bytes = io.BytesIO(
                uploaded_file.getvalue()
            )

            # Extract text from PDF.
            pages = extract_pdf_text(pdf_bytes)

            if not pages:
                st.warning(
                    "No extractable text found. "
                    "The PDF may be scanned or empty."
                )

            else:
                # Split document into chunks.
                chunks = create_chunks(
                    pages,
                    chunk_size=500,
                    overlap=100
                )

                st.success(
                    f"Successfully processed "
                    f"{len(pages)} pages and "
                    f"{len(chunks)} text chunks."
                )

                st.divider()

                st.subheader("Ask a Question")

                question = st.text_input(
                    "What would you like to investigate?",
                    placeholder=(
                        "Example: Why did operating expenses increase?"
                    )
                )

                if st.button("Retrieve Evidence"):

                    if question.strip():

                        result = answer_question(
                            question,
                            chunks
                        )

                        # Save findings between Streamlit reruns.
                        st.session_state["latest_qa_result"] = {
                            "question": question,
                            "answer": result["answer"],
                            "sources": result["sources"]
                        }

                        st.subheader("Research Results")

                        st.write(
                            result["answer"]
                        )

                        st.subheader("Supporting Evidence")

                        if result["sources"]:
                            for source in result["sources"]:

                                with st.expander(
                                    f"Page {source['page']} "
                                    f"| Similarity: {source['score']}"
                                ):
                                    st.write(
                                        source["text"]
                                    )

                        else:
                            st.warning(
                                "No relevant evidence found."
                            )

                    else:
                        st.warning(
                            "Please enter a question."
                        )

                # Display the saved answer after reruns.
                saved_result = st.session_state.get(
                    "latest_qa_result"
                )

                if saved_result:
                    st.divider()

                    st.caption(
                        f"Latest question: {saved_result['question']}"
                    )

                    st.subheader("Latest Research Answer")

                    st.write(
                        saved_result["answer"]
                    )

        except Exception as e:
            st.error(
                "Unable to process the uploaded document."
            )

            st.exception(e)


# =====================================================
# 9. DUE DILIGENCE REPORT GENERATOR
# =====================================================

st.divider()

st.subheader("Export Due Diligence Report")

st.write(
    "Generate a downloadable PDF containing financial "
    "analysis, risk findings and document intelligence."
)

if st.button("Generate Due Diligence Report"):

    try:
        # Retrieve the latest document findings, if available.
        qa_result = st.session_state.get(
            "latest_qa_result"
        )

        # Generate the PDF report.
        report_bytes = generate_due_diligence_report(
            analysis=analysis,
            historical=historical,
            risks=analysis["risks"],
            qa_result=qa_result
        )

        st.session_state["generated_report"] = report_bytes

        st.success(
            "Your due diligence report is ready!"
        )

    except Exception as e:
        st.error(
            "Unable to generate the report."
        )

        st.exception(e)


# Show download button after report generation.
if "generated_report" in st.session_state:

    st.download_button(
        label="📄 Download PDF Report",
        data=st.session_state["generated_report"],
        file_name="DealLens_Due_Diligence_Report.pdf",
        mime="application/pdf"
    )


# =====================================================
# 10. FOOTER
# =====================================================

st.sidebar.divider()

st.sidebar.caption(
    "DealLens AI | Business Intelligence Prototype"
)

st.sidebar.caption(
    "Developed using Python, FastAPI and Streamlit"
)
