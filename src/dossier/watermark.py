"""Watermark page creation for dossier PDFs."""

from __future__ import annotations

import io
from typing import Any

from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def create_watermark_page(text: str, opacity: float = 0.18) -> Any:
    """Create a watermark page as a PDF page object.

    Args:
        text: Watermark text.
        opacity: Opacity between 0 and 1.

    Returns:
        A PDF page object containing the watermark.
    """

    packet = io.BytesIO()
    page_width, page_height = A4
    can = canvas.Canvas(packet, pagesize=A4)

    can.setFont("Helvetica-Bold", 20)
    can.setFillColor(HexColor("#9B9B9B"))
    can.setFillAlpha(opacity)

    angle = 45
    spacing_x = 250
    spacing_y = 150
    start_x = -200
    start_y = -100

    y = start_y
    while y < page_height + 200:
        x = start_x
        while x < page_width + 300:
            can.saveState()
            can.translate(x, y)
            can.rotate(angle)
            can.drawString(0, 0, text)
            can.restoreState()
            x += spacing_x
        y += spacing_y

    can.save()
    packet.seek(0)
    return PdfReader(packet).pages[0]
