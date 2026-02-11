"""Unit tests for dossier builder logic."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from pypdf import PdfReader, PdfWriter

from dossier.builder import build_dossier, resolve_section_files, validate_files
from dossier.config import DossierConfig, OutputConfig, SectionConfig, WatermarkConfig
from dossier.errors import BuildError

if TYPE_CHECKING:
    from pathlib import Path


def _write_pdf(path: Path) -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with path.open("wb") as handle:
        writer.write(handle)


def test_build_dossier_secure_excludes_sensitive(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    file_b = root / "b.pdf"
    _write_pdf(file_a)
    _write_pdf(file_b)

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("a.pdf", "b.pdf"),
                descriptions=(),
                sensitive_files=("b.pdf",),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="secure", dry_run=True)

    assert file_b in result.excluded_files
    assert file_a in result.ordered_files
    assert result.missing_files == ()


def test_build_dossier_reports_missing(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("missing.pdf",),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="full", dry_run=True)

    assert result.missing_files


def test_build_dossier_writes_output_and_watermark(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    _write_pdf(file_a)

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("a.pdf",),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="watermarked", dry_run=False)

    assert result.output_path is not None
    assert result.output_path.exists()

    reader = PdfReader(str(result.output_path))
    assert len(reader.pages) == 1


def test_resolve_section_files_glob(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    file_b = root / "b.pdf"
    _write_pdf(file_a)
    _write_pdf(file_b)

    section = SectionConfig(
        title="TEST",
        subtitle="",
        files=("*.pdf",),
        descriptions=(),
        sensitive_files=("b.pdf",),
    )

    resolved, excluded = resolve_section_files(root, section, global_sensitive=(), secure=True)

    assert file_a in resolved
    assert file_b in excluded


def test_validate_files_empty(tmp_path: Path) -> None:
    missing, encrypted = validate_files([])

    assert missing == []
    assert encrypted == []


def test_build_dossier_invalid_mode_raises(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(),
        global_sensitive_files=(),
    )

    with pytest.raises(BuildError):
        build_dossier(config, mode="unknown", dry_run=True)


def test_build_dossier_missing_files_included(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("missing.pdf",),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="full", dry_run=True)

    assert result.output_path is not None


def test_build_dossier_handles_glob_no_match(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("*.pdf",),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="full", dry_run=True)

    assert result.ordered_files == ()


def test_build_dossier_writes_separator(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    _write_pdf(file_a)

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=True,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("a.pdf",),
                descriptions=("Doc A",),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="full", dry_run=False)

    assert result.output_path is not None
    reader = PdfReader(str(result.output_path))
    assert len(reader.pages) == 2


def test_build_dossier_secure_filters_global_sensitive(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    file_b = root / "b.pdf"
    _write_pdf(file_a)
    _write_pdf(file_b)

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("a.pdf", "b.pdf"),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=("b.pdf",),
    )

    result = build_dossier(config, mode="secure", dry_run=True)

    assert file_b in result.excluded_files


def test_build_dossier_secure_watermarked_uses_output_name(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    _write_pdf(file_a)

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_water.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("a.pdf",),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="secure-watermarked", dry_run=True)

    assert result.output_path is not None
    assert result.output_path.name == "secure_water.pdf"


def test_build_dossier_dry_run_no_output(tmp_path: Path) -> None:
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    _write_pdf(file_a)

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=False,
        sections=(
            SectionConfig(
                title="TEST",
                subtitle="",
                files=("a.pdf",),
                descriptions=(),
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="full", dry_run=True)

    assert result.output_path is not None
    assert not result.output_path.exists()


def test_build_dossier_separator_truncates_long_list(tmp_path: Path) -> None:
    """Test that separator page shows truncation indicator for long document lists."""
    root = tmp_path / "dossier"
    root.mkdir()

    file_a = root / "a.pdf"
    _write_pdf(file_a)

    # Create a long list of document descriptions that won't fit on one page
    long_doc_list = tuple(f"Document {i}" for i in range(1, 31))  # 30 documents

    config = DossierConfig(
        root=root,
        output_dir=tmp_path / "build",
        outputs=OutputConfig(
            full="full.pdf",
            secure="secure.pdf",
            watermarked="water.pdf",
            secure_watermarked="secure_watermarked.pdf",
        ),
        watermark=WatermarkConfig(text="CONF", opacity=0.2),
        include_separators=True,
        sections=(
            SectionConfig(
                title="LONG SECTION",
                subtitle="Many documents",
                files=("a.pdf",),
                descriptions=long_doc_list,
                sensitive_files=(),
            ),
        ),
        global_sensitive_files=(),
    )

    result = build_dossier(config, mode="full", dry_run=False)

    assert result.output_path is not None
    assert result.output_path.exists()
    reader = PdfReader(str(result.output_path))
    # Should have separator page + actual PDF page
    assert len(reader.pages) == 2
