"""Unit tests for YAML configuration parsing."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from dossier.config import load_config
from dossier.errors import ConfigError

if TYPE_CHECKING:
    from pathlib import Path


def test_load_config_minimal(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  include_separators: true
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.root.name == "dossier"
    assert config.output_dir.name == "build"
    assert config.outputs.full == "full.pdf"
    assert config.watermark.text == "CONFIDENTIAL"
    assert config.sections[0].title == "SECTION"


def test_load_config_missing_sections(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  include_separators: true
  sensitive_files: []
""",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_invalid_opacity(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
    opacity: 2
  include_separators: true
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_glob_allows_empty_descriptions(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  include_separators: true
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - "*.pdf"
    descriptions: []
    sensitive_files: []
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.sections[0].files == ("*.pdf",)


def test_load_config_empty_string_rejected(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
        """dossier:
  root: ""
  output_dir: build
  outputs:
    full: full.pdf
    secure: secure.pdf
    watermarked: watermarked.pdf
    secure_watermarked: secure_watermarked.pdf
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
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_resolves_relative_paths(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  include_separators: true
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.root.is_absolute()
    assert config.output_dir.is_absolute()


def test_load_config_invalid_yaml(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text("dossier: [", encoding="utf-8")

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_non_mapping_root(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text("- not-a-mapping", encoding="utf-8")

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_missing_file(tmp_path: Path) -> None:
    config_path = tmp_path / "missing.yml"

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_invalid_section_mapping(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  - not-a-mapping
""",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_invalid_list_field(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  include_separators: true
  sensitive_files: wrong

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_invalid_boolean(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
  include_separators: "yes"
  sensitive_files: []

sections:
  - title: SECTION
    subtitle: Example
    files:
      - a.pdf
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError):
        load_config(config_path)


def test_load_config_defaults_secure_watermarked(tmp_path: Path) -> None:
    config_path = tmp_path / "dossier.yml"
    config_path.write_text(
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
    descriptions:
      - Example A
    sensitive_files: []
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.outputs.secure_watermarked == "watermarked.pdf"
