"""Configuration loading and validation for dossier builds."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from dossier.errors import ConfigError


@dataclass(frozen=True)
class WatermarkConfig:
    """Watermark settings for secure output."""

    text: str
    opacity: float = 0.18


@dataclass(frozen=True)
class OutputConfig:
    """Output file names for dossier builds."""

    full: str
    secure: str
    watermarked: str
    secure_watermarked: str


@dataclass(frozen=True)
class SectionConfig:
    """Definition of a dossier section."""

    title: str
    subtitle: str
    files: tuple[str, ...]
    descriptions: tuple[str, ...] = field(default_factory=tuple)
    sensitive_files: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class DossierConfig:
    """Top-level dossier configuration."""

    root: Path
    output_dir: Path
    outputs: OutputConfig
    watermark: WatermarkConfig
    include_separators: bool
    sections: tuple[SectionConfig, ...]
    global_sensitive_files: tuple[str, ...]


def load_config(config_path: Path) -> DossierConfig:
    """Load and validate a dossier YAML configuration file.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Parsed and validated DossierConfig.

    Raises:
        ConfigError: If the file is missing or invalid.
    """

    if not config_path.exists():
        raise ConfigError(f"Config file not found: {config_path}")

    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML in {config_path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ConfigError("Config must be a YAML mapping at the top level")

    dossier = _expect_mapping(raw, "dossier")
    sections_raw = raw.get("sections")
    if not isinstance(sections_raw, list):
        raise ConfigError("Config requires a 'sections' list")

    base_dir = config_path.parent
    root = _resolve_path(base_dir, _expect_string(dossier, "root"))
    output_dir = _resolve_path(base_dir, _expect_string(dossier, "output_dir"))

    outputs_raw = _expect_mapping(dossier, "outputs")
    watermarked = _expect_string(outputs_raw, "watermarked")
    outputs = OutputConfig(
        full=_expect_string(outputs_raw, "full"),
        secure=_expect_string(outputs_raw, "secure"),
        watermarked=watermarked,
        secure_watermarked=_expect_string(
            outputs_raw,
            "secure_watermarked",
            default=outputs_raw.get("secure-watermarked", watermarked),
        ),
    )

    watermark_raw = _expect_mapping(dossier, "watermark")
    watermark = WatermarkConfig(
        text=_expect_string(watermark_raw, "text"),
        opacity=_expect_float(watermark_raw, "opacity", default=0.18),
    )

    include_separators = _expect_bool(dossier, "include_separators", default=True)
    global_sensitive_files = _expect_optional_list(dossier, "sensitive_files")

    sections = tuple(_parse_section(section, index) for index, section in enumerate(sections_raw))

    return DossierConfig(
        root=root,
        output_dir=output_dir,
        outputs=outputs,
        watermark=watermark,
        include_separators=include_separators,
        sections=sections,
        global_sensitive_files=tuple(global_sensitive_files),
    )


def _parse_section(section: Any, index: int) -> SectionConfig:
    if not isinstance(section, dict):
        raise ConfigError(f"Section {index + 1} must be a mapping")
    title = _expect_string(section, "title")
    subtitle = _expect_string(section, "subtitle", default="")
    files = _expect_list(section, "files")
    descriptions = _expect_optional_list(section, "descriptions")
    sensitive_files = _expect_optional_list(section, "sensitive_files")

    if descriptions and len(descriptions) != len(files) and not _has_glob(files):
        raise ConfigError(f"Section '{title}' descriptions must match files length ({len(files)})")

    return SectionConfig(
        title=title,
        subtitle=subtitle,
        files=tuple(files),
        descriptions=tuple(descriptions),
        sensitive_files=tuple(sensitive_files),
    )


def _expect_mapping(data: dict[str, Any], key: str) -> dict[str, Any]:
    value = data.get(key)
    if not isinstance(value, dict):
        raise ConfigError(f"Missing or invalid '{key}' mapping")
    return value


def _expect_string(data: dict[str, Any], key: str, default: str | None = None) -> str:
    value = data.get(key, default)
    if value is None:
        raise ConfigError(f"Missing or invalid '{key}' string")
    if not isinstance(value, str):
        raise ConfigError(f"Missing or invalid '{key}' string")
    if not value:
        raise ConfigError(f"'{key}' cannot be empty")
    return value


def _expect_bool(data: dict[str, Any], key: str, default: bool) -> bool:
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise ConfigError(f"'{key}' must be a boolean")
    return value


def _expect_float(data: dict[str, Any], key: str, default: float | None = None) -> float:
    value = data.get(key, default)
    if not isinstance(value, (int, float)):
        raise ConfigError(f"'{key}' must be a number")
    if not 0 <= float(value) <= 1:
        raise ConfigError(f"'{key}' must be between 0 and 1")
    return float(value)


def _expect_list(data: dict[str, Any], key: str) -> list[str]:
    value = data.get(key)
    if not isinstance(value, list):
        raise ConfigError(f"Missing or invalid '{key}' list")
    if not value:
        raise ConfigError(f"'{key}' list cannot be empty")
    if not all(isinstance(item, str) and item for item in value):
        raise ConfigError(f"'{key}' list must contain non-empty strings")
    return value


def _expect_optional_list(data: dict[str, Any], key: str) -> list[str]:
    value = data.get(key, [])
    if value is None:
        return []
    if not isinstance(value, list):
        raise ConfigError(f"'{key}' must be a list")
    if not all(isinstance(item, str) and item for item in value):
        raise ConfigError(f"'{key}' list must contain non-empty strings")
    return value


def _resolve_path(base_dir: Path, value: str) -> Path:
    path = Path(value).expanduser()
    if path.is_absolute():
        return path
    return (base_dir / path).resolve()


def _has_glob(paths: list[str]) -> bool:
    return any(any(char in path for char in "*?[") for path in paths)
