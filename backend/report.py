from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


# =====================================================
# 1. REPORT THEME
# =====================================================

NAVY = colors.HexColor("#17365D")
LIGHT_BLUE = colors.HexColor("#EAF2F8")
LIGHT_GREY = colors.HexColor("#F4F6F8")
DARK_GREY = colors.HexColor("#444444")
BORDER = colors.HexColor("#D8E0E8")

HIGH_BG = colors.HexColor("#FDECEC")
MEDIUM_BG = colors.HexColor("#FFF3DF")
LOW_BG = colors.HexColor("#EAF5ED")


# =====================================================
# 2. HELPER FUNCTIONS
# =====================================================

def safe_text(value):
    """Escape text before placing it in a ReportLab Paragraph."""
    return escape(str(value if value is not None else ""))


def format_number(value, decimals=2):
    """Format a numeric value safely."""
    try:
        return f"{float(value):,.{decimals}f}"
    except (ValueError, TypeError):
        return "N/A"


# =====================================================
# 3. PAGE FOOTER
# =====================================================

def add_page_footer(canvas, document):
    """Add page numbering and footer."""
    canvas.saveState()

    page_width, _ = A4

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(
        18 * mm,
        15 * mm,
        page_width - 18 * mm,
        15 * mm,
    )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(DARK_GREY)

    canvas.drawString(
        18 * mm,
        9 * mm,
        "DealLens AI | Due Diligence Report",
    )

    canvas.drawRightString(
        page_width - 18 * mm,
        9 * mm,
        f"Page {document.page}",
    )

    canvas.restoreState()


# =====================================================
# 4. REPORT STYLES
# =====================================================

def create_report_styles():
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="BrandTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=5,
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=15,
            textColor=DARK_GREY,
            alignment=TA_CENTER,
            spaceAfter=14,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=NAVY,
            spaceBefore=14,
            spaceAfter=8,
            keepWithNext=True,
        )
    )

    styles.add(
        ParagraphStyle(
            name="BodyCustom",
            parent=styles["BodyText"],
            fontSize=9,
            leading=14,
            textColor=DARK_GREY,
            spaceAfter=6,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallCustom",
            parent=styles["BodyText"],
            fontSize=8,
            leading=11,
            textColor=DARK_GREY,
        )
    )

    styles.add(
        ParagraphStyle(
            name="TableHeader",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=11,
            textColor=colors.white,
        )
    )

    styles.add(
        ParagraphStyle(
            name="TableBody",
            parent=styles["Normal"],
            fontSize=8.5,
            leading=12,
            textColor=DARK_GREY,
        )
    )

    styles.add(
        ParagraphStyle(
            name="RiskHeading",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=13,
            textColor=NAVY,
        )
    )

    return styles


# =====================================================
# 5. GENERATE DUE DILIGENCE REPORT
# =====================================================

def generate_due_diligence_report(
    analysis,
    historical,
    risks,
    qa_result=None,
):
    """
    Generate a PDF due diligence report.

    Args:
        analysis: Financial analysis dictionary.
        historical: Historical financial data as a pandas DataFrame.
        risks: List of financial risk dictionaries.
        qa_result: Optional document question-and-answer result.

    Returns:
        PDF report as bytes.
    """

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=22 * mm,
        title="DealLens AI Due Diligence Report",
        author="DealLens AI",
    )

    styles = create_report_styles()
    story = []

    # =================================================
    # SECTION 1: REPORT HEADER
    # =================================================

    company = safe_text(analysis.get("company", "Company"))
    year = safe_text(analysis.get("year", "N/A"))

    story.append(Paragraph("DEALLENS AI", styles["BrandTitle"]))

    story.append(
        Paragraph(
            "BUSINESS DUE DILIGENCE &amp; RISK INTELLIGENCE REPORT",
            styles["ReportSubtitle"],
        )
    )

    header_data = [
        [
            Paragraph("<b>Company</b>", styles["TableBody"]),
            Paragraph(company, styles["TableBody"]),
            Paragraph("<b>Financial Year</b>", styles["TableBody"]),
            Paragraph(year, styles["TableBody"]),
        ],
        [
            Paragraph("<b>Report Type</b>", styles["TableBody"]),
            Paragraph("Financial and Document Review", styles["TableBody"]),
            Paragraph("<b>Currency</b>", styles["TableBody"]),
            Paragraph("INR Crore", styles["TableBody"]),
        ],
    ]

    header_table = Table(
        header_data,
        colWidths=[25 * mm, 65 * mm, 30 * mm, 40 * mm],
    )

    header_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.3, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    story.append(header_table)

    # =================================================
    # SECTION 2: FINANCIAL SUMMARY
    # =================================================

    story.append(
        Paragraph(
            "1. Executive Financial Summary",
            styles["SectionHeading"],
        )
    )

    metrics = [
        ("Revenue", f"INR {format_number(analysis.get('revenue'))} Cr"),
        (
            "Revenue Growth",
            f"{format_number(analysis.get('revenue_growth'))}%",
        ),
        (
            "Net Profit Margin",
            f"{format_number(analysis.get('net_profit_margin'))}%",
        ),
        (
            "Operating Margin",
            f"{format_number(analysis.get('operating_margin'))}%",
        ),
        ("Current Ratio", format_number(analysis.get("current_ratio"))),
        (
            "Operating Cash Flow",
            f"INR {format_number(analysis.get('operating_cash_flow'))} Cr",
        ),
    ]

    metric_data = [
        [
            Paragraph("Financial Indicator", styles["TableHeader"]),
            Paragraph("Latest Value", styles["TableHeader"]),
        ]
    ]

    for name, value in metrics:
        metric_data.append(
            [
                Paragraph(safe_text(name), styles["TableBody"]),
                Paragraph(safe_text(value), styles["TableBody"]),
            ]
        )

    metric_table = Table(
        metric_data,
        colWidths=[85 * mm, 75 * mm],
        repeatRows=1,
    )

    metric_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, LIGHT_GREY],
                ),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    story.append(metric_table)

    # =================================================
    # SECTION 3: HISTORICAL PERFORMANCE
    # =================================================

    story.append(
        Paragraph(
            "2. Historical Financial Performance",
            styles["SectionHeading"],
        )
    )

    history_data = [
        [
            Paragraph("Year", styles["TableHeader"]),
            Paragraph("Revenue", styles["TableHeader"]),
            Paragraph("Net Income", styles["TableHeader"]),
            Paragraph("Operating Cash Flow", styles["TableHeader"]),
        ]
    ]

    for _, row in historical.iterrows():
        history_data.append(
            [
                str(int(row["year"])),
                format_number(row["revenue"]),
                format_number(row["net_income"]),
                format_number(row["operating_cash_flow"]),
            ]
        )

    history_table = Table(
        history_data,
        colWidths=[25 * mm, 35 * mm, 35 * mm, 65 * mm],
        repeatRows=1,
    )

    history_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, LIGHT_GREY],
                ),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    story.append(history_table)
    story.append(Spacer(1, 3 * mm))

    story.append(
        Paragraph(
            "All historical financial amounts are in INR crore.",
            styles["SmallCustom"],
        )
    )

    # =================================================
    # SECTION 4: FINANCIAL RISK ASSESSMENT
    # =================================================

    story.append(
        Paragraph(
            "3. Financial Risk Assessment",
            styles["SectionHeading"],
        )
    )

    if risks:
        for risk in risks:
            severity = str(risk.get("severity", "Unspecified"))

            if severity.lower() == "high":
                background = HIGH_BG
            elif severity.lower() == "medium":
                background = MEDIUM_BG
            elif severity.lower() == "low":
                background = LOW_BG
            else:
                background = LIGHT_GREY

            risk_content = [
                Paragraph(
                    safe_text(risk.get("risk", "Risk Indicator")),
                    styles["RiskHeading"],
                ),
                Paragraph(
                    f"<b>Severity:</b> {safe_text(severity)}",
                    styles["SmallCustom"],
                ),
                Spacer(1, 2 * mm),
                Paragraph(
                    safe_text(risk.get("observation", "")),
                    styles["BodyCustom"],
                ),
            ]

            risk_table = Table([[risk_content]], colWidths=[160 * mm])

            risk_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), background),
                        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                        ("LEFTPADDING", (0, 0), (-1, -1), 9),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                        ("TOPPADDING", (0, 0), (-1, -1), 8),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )

            story.append(
                KeepTogether(
                    [
                        risk_table,
                        Spacer(1, 3 * mm),
                    ]
                )
            )
    else:
        story.append(
            Paragraph(
                "No risk indicators were identified.",
                styles["BodyCustom"],
            )
        )

    # =================================================
    # SECTION 5: DOCUMENT INTELLIGENCE
    # =================================================

    story.append(
        Paragraph(
            "4. Document Intelligence Findings",
            styles["SectionHeading"],
        )
    )

    if qa_result and qa_result.get("answer"):
        question = qa_result.get("question", "Not provided")
        answer = qa_result.get("answer", "")

        story.append(
            Paragraph(
                f"<b>Question:</b> {safe_text(question)}",
                styles["BodyCustom"],
            )
        )

        story.append(
            Paragraph(
                f"<b>Answer:</b> {safe_text(answer)}",
                styles["BodyCustom"],
            )
        )

        sources = qa_result.get("sources", [])

        if sources:
            source_pages = sorted(
                {
                    str(source.get("page", "N/A"))
                    for source in sources
                    if source.get("page") is not None
                }
            )

            if source_pages:
                pages_text = ", ".join(source_pages)

                story.append(
                    Paragraph(
                        f"<b>Source page(s):</b> {safe_text(pages_text)}",
                        styles["SmallCustom"],
                    )
                )
    else:
        story.append(
            Paragraph(
                "No document intelligence findings were included.",
                styles["BodyCustom"],
            )
        )

    # =================================================
    # SECTION 6: DISCLAIMER
    # =================================================

    story.append(
        Paragraph(
            "5. Important Disclaimer",
            styles["SectionHeading"],
        )
    )

    disclaimer = (
        "This report is generated by the DealLens AI prototype. "
        "The demonstration company and financial dataset are synthetic "
        "and fictional. Risk indicators are rule-based screening signals "
        "and do not establish actual financial distress. Document answers "
        "are extractive and depend on the uploaded document. This report "
        "is for demonstration and educational purposes only. It is not "
        "investment, legal, accounting or financial advice."
    )

    story.append(
        Paragraph(
            safe_text(disclaimer),
            styles["SmallCustom"],
        )
    )

    # =================================================
    # SECTION 7: BUILD PDF
    # =================================================

    document.build(
        story,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer,
    )

    buffer.seek(0)
    return buffer.getvalue()