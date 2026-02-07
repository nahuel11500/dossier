"""Command-line interface for dossier."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from dossier import __app_name__, __version__
from dossier.builder import build_dossier
from dossier.config import DossierConfig, load_config
from dossier.errors import ConfigError


app = typer.Typer(
    name=__app_name__,
    help="Build rental application PDF dossiers.",
    add_completion=True,
    no_args_is_help=True,
)

console = Console()


def version_callback(value: bool) -> None:
    """Print version and exit."""

    if value:
        console.print(f"[bold]{__app_name__}[/bold] version [green]{__version__}[/green]")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        None,
        "--version",
        "-V",
        help="Show version and exit.",
        callback=version_callback,
        is_eager=True,
    ),
) -> None:
    """Build a dossier from a YAML config."""
    return None


@app.command()
def init(
    config_path: Path = typer.Option(
        Path("dossier.yml"),
        "--config",
        "-c",
        help="Path to write the starter YAML config.",
    ),
) -> None:
    """Write a starter dossier.yml config file."""

    if config_path.exists():
        console.print(f"[red]Config already exists:[/red] {config_path}")
        raise typer.Exit(code=1)

    config_path.write_text(_starter_config(), encoding="utf-8")
    console.print(f"[green]Created:[/green] {config_path}")


@app.command()
def check(
    config_path: Path = typer.Option(
        Path("dossier.yml"),
        "--config",
        "-c",
        help="Path to YAML config.",
    ),
    root: Path | None = typer.Option(None, "--root", help="Override root folder from config."),
) -> None:
    """Validate configuration and report missing/encrypted files."""

    config = _load_with_overrides(config_path, root=root)
    result = build_dossier(
        config, mode="full", include_separators=config.include_separators, dry_run=True
    )

    if result.missing_files or result.encrypted_files:
        _print_validation_summary(result, config)
        raise typer.Exit(code=1)

    _print_validation_summary(result, config)
    console.print("[green]All files look good.[/green]")


@app.command()
def build(
    mode: str = typer.Option(
        "full",
        "--mode",
        "-m",
        help="Build mode: full, secure, watermarked, or secure-watermarked.",
    ),
    config_path: Path = typer.Option(
        Path("dossier.yml"),
        "--config",
        "-c",
        help="Path to YAML config.",
    ),
    root: Path | None = typer.Option(None, "--root", help="Override root folder from config."),
    output_dir: Path | None = typer.Option(
        None, "--output-dir", help="Override output directory from config."
    ),
    no_separators: bool = typer.Option(False, "--no-separators", help="Disable separator pages."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate without writing output."),
) -> None:
    """Build a dossier PDF from YAML configuration."""

    mode = mode.lower().strip()
    if mode not in {"full", "secure", "watermarked", "secure-watermarked"}:
        console.print(
            "[red]Invalid mode. Use full, secure, watermarked, or secure-watermarked.[/red]"
        )
        raise typer.Exit(code=1)

    config = _load_with_overrides(config_path, root=root, output_dir=output_dir)
    result = build_dossier(
        config,
        mode=mode,
        include_separators=False if no_separators else None,
        dry_run=dry_run,
    )

    _print_validation_summary(result, config)

    if result.missing_files or result.encrypted_files:
        console.print("[red]Fix the issues above before building.[/red]")
        raise typer.Exit(code=1)

    if dry_run:
        console.print("[yellow]Dry run complete. No file written.[/yellow]")
        return None

    if result.output_path is None:
        console.print("[red]No output created.[/red]")
        raise typer.Exit(code=1)

    console.print(f"[green]Created:[/green] {result.output_path}")
    return None


def _load_with_overrides(
    config_path: Path,
    root: Path | None = None,
    output_dir: Path | None = None,
) -> DossierConfig:
    try:
        config = load_config(config_path)
    except ConfigError as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    if root is not None:
        config = config.__class__(
            root=root,
            output_dir=config.output_dir,
            outputs=config.outputs,
            watermark=config.watermark,
            include_separators=config.include_separators,
            sections=config.sections,
            global_sensitive_files=config.global_sensitive_files,
        )

    if output_dir is not None:
        config = config.__class__(
            root=config.root,
            output_dir=output_dir,
            outputs=config.outputs,
            watermark=config.watermark,
            include_separators=config.include_separators,
            sections=config.sections,
            global_sensitive_files=config.global_sensitive_files,
        )

    return config


def _print_validation_summary(result: object, config: DossierConfig) -> None:
    table = Table(title="Dossier Check")
    table.add_column("Item", style="cyan")
    table.add_column("Value", style="green")

    if hasattr(result, "ordered_files"):
        ordered_files = getattr(result, "ordered_files")
        table.add_row("Files", str(len(ordered_files)))

    if hasattr(result, "excluded_files"):
        excluded_files = getattr(result, "excluded_files")
        table.add_row("Excluded", str(len(excluded_files)))

    missing_files = getattr(result, "missing_files", ())
    encrypted_files = getattr(result, "encrypted_files", ())
    table.add_row("Missing", str(len(missing_files)))
    table.add_row("Encrypted", str(len(encrypted_files)))
    table.add_row("Root", str(config.root))
    table.add_row("Output Dir", str(config.output_dir))

    console.print(table)

    if missing_files:
        console.print("[red]Missing files:[/red]")
        for path in missing_files:
            console.print(f"  - {path}")

    if encrypted_files:
        console.print("[red]Encrypted files:[/red]")
        for path in encrypted_files:
            console.print(f"  - {path}")


def _starter_config() -> str:
    return """dossier:
  root: dossier
  output_dir: build
  outputs:
    full: Dossier_Location_Complet.pdf
    secure: Dossier_Location_Complet_SECURISE.pdf
    watermarked: Dossier_Location_Complet_FILIGRANE.pdf
    secure_watermarked: Dossier_Location_Complet_SECURISE_FILIGRANE.pdf
  watermark:
    text: CONFIDENTIEL - USAGE LOCATION
    opacity: 0.18
  include_separators: true
  sensitive_files: []

sections:
  - title: PRESENTATION
    subtitle: Rental application
    files:
      - 1_Prez.pdf
    descriptions:
      - Presentation
    sensitive_files: []
"""


if __name__ == "__main__":
    app()
