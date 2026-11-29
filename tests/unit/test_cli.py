"""Unit tests for the CLI module."""

from __future__ import annotations

from contextlib import chdir, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from pypdf import PdfWriter
from typer.testing import CliRunner

from dossier.cli import app

if TYPE_CHECKING:
    from collections.abc import Iterator

runner = CliRunner()


@contextmanager
def isolated_filesystem() -> Iterator[None]:
    """Run the block in a fresh temporary directory (Typer's CliRunner no longer offers it)."""
    with TemporaryDirectory() as tmp, chdir(tmp):
        yield


def _write_pdf(path: Path) -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with path.open("wb") as handle:
        writer.write(handle)


def test_cli_init_writes_config(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    result = runner.invoke(app, ["init", "--config", str(config_path)])

    assert result.exit_code == 0
    assert config_path.exists()


def test_cli_build_invalid_mode(tmp_path: Path) -> None:
    result = runner.invoke(app, ["build", "--mode", "unknown", "--config", "missing.yml"])

    assert result.exit_code != 0


def test_cli_build_missing_config(tmp_path: Path) -> None:
    result = runner.invoke(app, ["check", "--config", "missing.yml"])

    assert result.exit_code != 0


def test_cli_check_and_build_success() -> None:
    with isolated_filesystem():
        root = Path("dossier")
        root.mkdir()
        _write_pdf(root / "a.pdf")

        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: false
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        check_result = runner.invoke(app, ["check", "--config", "dossier.yml"])
        assert check_result.exit_code == 0

        build_result = runner.invoke(app, ["build", "--mode", "full", "--config", "dossier.yml"])
        assert build_result.exit_code == 0
        assert Path("build/full.pdf").exists()


def test_cli_build_with_overrides() -> None:
    with isolated_filesystem():
        root = Path("source")
        root.mkdir()
        _write_pdf(root / "a.pdf")

        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: false
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        result = runner.invoke(
            app,
            [
                "build",
                "--mode",
                "full",
                "--config",
                "dossier.yml",
                "--root",
                "source",
                "--output-dir",
                "out",
            ],
        )

        assert result.exit_code == 0
        assert Path("out/full.pdf").exists()


def test_cli_check_missing_files() -> None:
    with isolated_filesystem():
        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: false
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - missing.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        result = runner.invoke(app, ["check", "--config", "dossier.yml"])
        assert result.exit_code != 0


def test_cli_build_no_output_path() -> None:
    with isolated_filesystem():
        root = Path("dossier")
        root.mkdir()
        _write_pdf(root / "a.pdf")

        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: false
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        result = runner.invoke(
            app,
            ["build", "--mode", "full", "--config", "dossier.yml", "--dry-run"],
        )

        assert result.exit_code == 0


def test_cli_version_flag() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0


def test_cli_check_with_root_override() -> None:
    with isolated_filesystem():
        root = Path("root")
        root.mkdir()
        _write_pdf(root / "a.pdf")

        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: false
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        result = runner.invoke(app, ["check", "--config", "dossier.yml", "--root", "root"])

        assert result.exit_code == 0


def test_cli_build_no_separators_flag() -> None:
    with isolated_filesystem():
        root = Path("dossier")
        root.mkdir()
        _write_pdf(root / "a.pdf")

        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: true
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        runner.invoke(
            app,
            ["build", "--mode", "full", "--config", "dossier.yml", "--no-separators"],
        )


def test_cli_build_secure_watermarked_mode() -> None:
    with isolated_filesystem():
        root = Path("dossier")
        root.mkdir()
        _write_pdf(root / "a.pdf")

        Path("dossier.yml").write_text(
            """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
  watermark:
    text: CONFIDENTIAL
    opacity: 0.2
  include_separators: false
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions: []
    sensitive_files: []
""",
            encoding="utf-8",
        )

        result = runner.invoke(
            app,
            ["build", "--mode", "secure-watermarked", "--config", "dossier.yml"],
        )

        assert result.exit_code == 0
