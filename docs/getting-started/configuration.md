# Configuration

`dossier` reads a YAML configuration file (default: `dossier.yml`).

## Minimal Example

```yaml
dossier:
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
```

## Example Dossier

The repository includes `examples/dossier.yml` and a matching folder structure under `examples/dossier/`.
Use it to test the CLI quickly.

## Fields

- `dossier.root`: Base folder containing PDFs.
- `dossier.output_dir`: Output folder for generated PDFs.
- `dossier.outputs`: File names for full, secure, watermarked, and secure-watermarked builds (use `--mode full|secure|watermarked|secure-watermarked`).
- `dossier.watermark`: Watermark text and opacity (0..1).
- `dossier.include_separators`: Whether to insert section separators.
- `dossier.sensitive_files`: Global list of files to exclude in secure builds.
- `sections`: Ordered list of sections.
  - `title`: Section title for separators.
  - `subtitle`: Optional subtitle.
  - `files`: Ordered files or glob patterns.
  - `descriptions`: Optional list of document descriptions.
  - `sensitive_files`: Section-specific exclusions.

## Glob Patterns

You can include files with glob patterns in `files`:

```yaml
files:
  - "Nahuel/Bulletin*.pdf"
```

If you use globs, `descriptions` can be empty.
