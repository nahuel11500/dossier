"""Shared fixtures for dossier tests."""

from pathlib import Path

import pytest
from pypdf import PdfWriter


@pytest.fixture()
def temp_pdf(tmp_path: Path) -> Path:
    """Create a tiny PDF file for testing."""

    pdf_path = tmp_path / "sample.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with pdf_path.open("wb") as handle:
        writer.write(handle)
    return pdf_path
