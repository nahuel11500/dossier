"""Separator page creation for dossier PDFs."""

from __future__ import annotations

import io
from typing import TYPE_CHECKING, Any

from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

if TYPE_CHECKING:
    from collections.abc import Iterable


def create_separator_page(title: str, subtitle: str, documents: Iterable[str]) -> Any:
    """Create a separator page as a PDF page object.

    Args:
        title: Section title.
        subtitle: Section subtitle.
        documents: Document description list.

    Returns:
        A PDF page object containing the separator page.
    """

    packet = io.BytesIO()
    page_width, page_height = A4
    can = canvas.Canvas(packet, pagesize=A4)

    can.setFillColor(HexColor("#F2F2F2"))
    can.rect(0, 0, page_width, page_height, fill=True, stroke=False)

    can.setFillColor(HexColor("#2B2B2B"))
    can.setFont("Helvetica-Bold", 28)
    title_width = can.stringWidth(title, "Helvetica-Bold", 28)
    can.drawString((page_width - title_width) / 2, page_height / 2 + 90, title)

    if subtitle:
        can.setFont("Helvetica", 16)
        can.setFillColor(HexColor("#5C5C5C"))
        subtitle_width = can.stringWidth(subtitle, "Helvetica", 16)
        can.drawString((page_width - subtitle_width) / 2, page_height / 2 + 55, subtitle)

    can.setStrokeColor(HexColor("#9B9B9B"))
    can.setLineWidth(2)
    can.line(page_width / 4, page_height / 2 + 30, 3 * page_width / 4, page_height / 2 + 30)

    doc_list = list(documents)
    if doc_list:
        can.setFillColor(HexColor("#4A4A4A"))
        can.setFont("Helvetica", 11)
        y_position = page_height / 2 - 10
        can.drawString(80, y_position, "Documents included:")
        y_position -= 24
        can.setFont("Helvetica", 10)
        rendered_count = 0
        for doc in doc_list:
            if y_position < 100:
                break
            can.drawString(100, y_position, f"- {doc}")
            y_position -= 18
            rendered_count += 1

        # Show truncation indicator if not all documents fit
        if rendered_count < len(doc_list):
            remaining = len(doc_list) - rendered_count
            can.setFillColor(HexColor("#9B9B9B"))
            can.setFont("Helvetica-Oblique", 9)
            can.drawString(
                100, y_position, f"... and {remaining} more document{'s' if remaining > 1 else ''}"
            )

    can.save()
    packet.seek(0)
    return PdfReader(packet).pages[0]
