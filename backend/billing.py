
from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


BASE_DIR = Path(__file__).resolve().parent.parent
RECEIPT_DIR = BASE_DIR / "receipts"


def generate_receipt(order_id, customer_name, phone, cart, total):
    """Generate and save a PDF receipt."""

    RECEIPT_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RECEIPT_DIR / f"order_{order_id}.pdf"

    document = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "RestaurantTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=colors.HexColor("#e85d04"),
        alignment=TA_CENTER
    )

    center_style = ParagraphStyle(
        "CenterText",
        parent=styles["Normal"],
        alignment=TA_CENTER
    )

    right_style = ParagraphStyle(
        "RightText",
        parent=styles["Normal"],
        alignment=TA_RIGHT
    )

    story = []

    story.append(
        Paragraph("TASTE OF INDIA", title_style)
    )

    story.append(
        Paragraph("Restaurant Order Receipt", center_style)
    )

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(f"<b>Order ID:</b> #{order_id}", styles["Normal"])
    )

    story.append(
        Paragraph(f"<b>Customer:</b> {customer_name}", styles["Normal"])
    )

    story.append(
        Paragraph(f"<b>Phone:</b> {phone}", styles["Normal"])
    )

    story.append(
        Paragraph(
            f"<b>Date:</b> {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 25))

    table_data = [
        ["Food Item", "Quantity", "Price", "Subtotal"]
    ]

    for item in cart.values():

        name = item["name"]
        quantity = item["quantity"]
        price = item["price"]
        subtotal = quantity * price

        table_data.append([
            Paragraph(name, styles["Normal"]),
            str(quantity),
            f"Rs. {price:.2f}",
            f"Rs. {subtotal:.2f}"
        ])

    table = Table(
        table_data,
        colWidths=[210, 65, 85, 100]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e85d04")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10)
    ]))

    story.append(table)
    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            f"<b>GRAND TOTAL: Rs. {total:.2f}</b>",
            right_style
        )
    )

    story.append(Spacer(1, 35))

    story.append(
        Paragraph("Thank you for ordering with us!", center_style)
    )

    story.append(
        Paragraph("Visit Taste of India again.", center_style)
    )

    document.build(story)

    return file_path
