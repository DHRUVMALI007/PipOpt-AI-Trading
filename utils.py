from reportlab.platypus import *
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime
import io

def generate_pdf_report(metrics, sl, tp):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()

    title = ParagraphStyle(
        'title',
        parent=styles['Heading1'],
        alignment=1
    )

    elements = []

    elements.append(Paragraph("📊 PipOpt Trading Report", title))

    date = datetime.now().strftime("%d-%m-%Y %H:%M")
    elements.append(Paragraph(f"Generated: {date}", styles['Normal']))
    elements.append(Spacer(1, 10))

    table_data = [
        ["Metric", "Value"],
        ["Final Balance", metrics.get("FinalBalance", 0)],
        ["Profit Factor", metrics.get("ProfitFactor", 0)],
        ["Win Rate", metrics.get("WinRate", 0)]
    ]

    table = Table(table_data)
    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.grey)
    ]))

    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    return buffer
