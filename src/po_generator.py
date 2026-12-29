"""
HyperStock: Automated Supplier Purchase Order (PO) PDF Engine
Generates official, print-ready B2B Purchase Orders for quick-commerce replenishment.
"""

import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
PO_OUTPUT_DIR = os.path.join(DATA_DIR, "purchase_orders")
os.makedirs(PO_OUTPUT_DIR, exist_ok=True)

def generate_supplier_po_pdf(supplier_name: str, items_df: list) -> str:
    """Generates an official PDF Purchase Order for a specific distributor/supplier."""
    po_number = f"PO-HYPER-{datetime.now().strftime('%Y%m%d')}-{np_random_id()}"
    pdf_filename = f"{supplier_name.replace(' ', '_')}_{po_number}.pdf"
    pdf_path = os.path.join(PO_OUTPUT_DIR, pdf_filename)

    doc = SimpleDocTemplate(pdf_path, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    # Custom Luxury Dark/Gold Branding Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'SubTitle',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#64748b")
    )

    elements = []

    # Header
    elements.append(Paragraph("<b>HYPERSTOCK QUICK-COMMERCE FULFILLMENT</b>", title_style))
    elements.append(Paragraph("<b>Autonomous Dark Store Replenishment Network</b> | 10-Minute SLA Facility", subtitle_style))
    elements.append(Spacer(1, 15))

    # PO Info & Supplier Box
    info_data = [
        [
            Paragraph(f"<b>PURCHASE ORDER:</b> {po_number}<br/><b>Date:</b> {datetime.now().strftime('%d %B %Y, %H:%M')}<br/><b>Payment Terms:</b> Net 15 Days", styles['Normal']),
            Paragraph(f"<b>SUPPLIER / DISTRIBUTOR:</b><br/><b>{supplier_name}</b><br/>Authorized Regional Depot<br/>GSTIN: 07AAACH7409R1ZZ", styles['Normal'])
        ]
    ]
    info_table = Table(info_data, colWidths=[270, 270])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('PADDING', (0,0), (-1,-1), 10),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 15))

    # Line Items Table
    table_headers = ["SKU Code", "Product Description", "Lead Time", "Order Qty", "Unit Cost", "Total (INR)"]
    table_rows = [table_headers]

    subtotal = 0.0
    for it in items_df:
        qty = it.get("recommended_reorder_qty", 0)
        if qty <= 0: continue
        cost = it.get("unit_cost", 0)
        line_total = qty * cost
        subtotal += line_total
        table_rows.append([
            it.get("sku_id", ""),
            it.get("sku_name", ""),
            f"{it.get('lead_time_hrs', 0)} hrs",
            f"{qty:,} units",
            f"INR {cost:,.2f}",
            f"INR {line_total:,.2f}"
        ])

    gst_amount = subtotal * 0.05 # 5% FMCG GST
    grand_total = subtotal + gst_amount

    # Financial Summary Rows
    table_rows.append(["", "", "", "", "<b>Subtotal:</b>", f"<b>INR {subtotal:,.2f}</b>"])
    table_rows.append(["", "", "", "", "<b>GST (5%):</b>", f"<b>INR {gst_amount:,.2f}</b>"])
    table_rows.append(["", "", "", "", "<b>Grand Total:</b>", f"<b>INR {grand_total:,.2f}</b>"])

    item_table = Table(table_rows, colWidths=[65, 205, 60, 65, 70, 75])
    item_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('ALIGN', (3,1), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-4), 0.5, colors.HexColor("#e2e8f0")),
        ('LINEABOVE', (4,-3), (-1,-1), 1, colors.HexColor("#1e293b")),
        ('BACKGROUND', (4,-1), (-1,-1), colors.HexColor("#f1f5f9")),
    ]))
    elements.append(item_table)
    elements.append(Spacer(1, 20))

    # Authorized Signature & Dispatch SLA Note
    footer_text = "<b>Delivery SLA:</b> Goods must be unloaded at Dark Store Bay #2 within scheduled supplier lead time.<br/><b>System Verification:</b> Generated autonomously by HyperStock Demand Optimization Engine."
    elements.append(Paragraph(footer_text, subtitle_style))

    doc.build(elements)
    return pdf_path

def np_random_id():
    import random
    return str(random.randint(1000, 9999))
