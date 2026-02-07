"""Build dossier PDFs from configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from pypdf import PdfReader, PdfWriter

from dossier.errors import BuildError
from dossier.separators import create_separator_page
from dossier.watermark import create_watermark_page

if TYPE_CHECKING:
    from collections.abc import Iterable

    from dossier.config import DossierConfig, SectionConfig


@dataclass(frozen=True)
class BuildResult:
    """Result details for a dossier build."""

    mode: str
    output_path: Path | None
    ordered_files: tuple[Path, ...]
    excluded_files: tuple[Path, ...]
    missing_files: tuple[Path, ...]
    encrypted_files: tuple[Path, ...]


def resolve_section_files(
    root: Path,
    section: SectionConfig,
    global_sensitive: Iterable[str],
    secure: bool,
) -> tuple[list[Path], list[Path]]:
    """Resolve section files and optionally filter sensitive files."""

    resolved: list[Path] = []
    excluded: list[Path] = []
    sensitive_set = {_normalize_sensitive(path) for path in global_sensitive}
    sensitive_set.update(_normalize_sensitive(path) for path in section.sensitive_files)

    for rel_path in section.files:
        if _is_glob_pattern(rel_path):
            for match in _glob_paths(root, rel_path):
                rel_norm = _normalize_relative(match, root)
                if secure and rel_norm in sensitive_set:
                    excluded.append(match)
                else:
                    resolved.append(match)
            continue

        path = root / rel_path
        rel_norm = _normalize_sensitive(rel_path)
        if secure and rel_norm in sensitive_set:
            excluded.append(path)
            continue
        resolved.append(path)

    return resolved, excluded


def gather_files(
    config: DossierConfig,
    secure: bool,
) -> tuple[list[Path], list[Path]]:
    """Collect ordered and excluded files for build."""

    ordered: list[Path] = []
    excluded: list[Path] = []

    for section in config.sections:
        section_files, section_excluded = resolve_section_files(
            config.root, section, config.global_sensitive_files, secure
        )
        ordered.extend(section_files)
        excluded.extend(section_excluded)

    return ordered, excluded


def validate_files(files: Iterable[Path]) -> tuple[list[Path], list[Path]]:
    """Return missing and encrypted files."""

    missing: list[Path] = []
    encrypted: list[Path] = []

    for path in files:
        if not path.exists():
            missing.append(path)
            continue
        try:
            reader = PdfReader(str(path))
        except Exception as exc:  # pragma: no cover - defensive
            raise BuildError(f"Failed to read PDF: {path}: {exc}") from exc
        if reader.is_encrypted:
            encrypted.append(path)

    return missing, encrypted


def build_dossier(
    config: DossierConfig,
    mode: str,
    include_separators: bool | None = None,
    dry_run: bool = False,
) -> BuildResult:
    """Build dossier PDFs from the configuration.

    Args:
        config: Parsed dossier configuration.
        mode: Build mode: full, secure, watermarked.
        include_separators: Override separator inclusion.
        dry_run: If true, validate and return without writing output.

    Returns:
        BuildResult with output details.
    """

    secure = mode in {"secure", "secure-watermarked"}
    include_separators = (
        config.include_separators if include_separators is None else include_separators
    )

    ordered_files, excluded = gather_files(config, secure=secure)
    missing, encrypted = validate_files(ordered_files)

    output_name = _output_name(config, mode)
    output_path = config.output_dir / output_name

    if missing or encrypted:
        return BuildResult(
            mode=mode,
            output_path=output_path,
            ordered_files=tuple(ordered_files),
            excluded_files=tuple(excluded),
            missing_files=tuple(missing),
            encrypted_files=tuple(encrypted),
        )

    writer = PdfWriter()

    for section in config.sections:
        section_files, _ = resolve_section_files(
            config.root, section, config.global_sensitive_files, secure
        )
        if include_separators:
            doc_list = section.descriptions or [
                _normalize_relative(path, config.root) for path in section_files
            ]
            sep_page = create_separator_page(section.title, section.subtitle, doc_list)
            writer.add_page(sep_page)

        for file_path in section_files:
            reader = PdfReader(str(file_path))
            for page in reader.pages:
                writer.add_page(page)

    if mode in {"watermarked", "secure-watermarked"}:
        watermark_page = create_watermark_page(config.watermark.text, config.watermark.opacity)
        for page in writer.pages:
            page.merge_page(watermark_page)

    if not dry_run:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("wb") as handle:
            writer.write(handle)

    return BuildResult(
        mode=mode,
        output_path=output_path,
        ordered_files=tuple(ordered_files),
        excluded_files=tuple(excluded),
        missing_files=(),
        encrypted_files=(),
    )


def _output_name(config: DossierConfig, mode: str) -> str:
    if mode == "full":
        return config.outputs.full
    if mode == "secure":
        return config.outputs.secure
    if mode == "watermarked":
        return config.outputs.watermarked
    if mode == "secure-watermarked":
        return config.outputs.secure_watermarked
    raise BuildError(f"Unknown build mode: {mode}")


def _is_glob_pattern(path: str) -> bool:
    return any(char in path for char in "*?[")


def _glob_paths(root: Path, pattern: str) -> list[Path]:
    matches = [match for match in root.glob(pattern) if match.is_file()]
    return sorted(matches, key=lambda item: item.as_posix())


def _normalize_sensitive(path: str) -> str:
    return Path(path).as_posix()


def _normalize_relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()
