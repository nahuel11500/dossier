# Examples

This folder contains a minimal example dossier to help you get started quickly.

Note: secure builds exclude only the files listed in `sensitive_files`.

## Quick Run

```bash
uv run dossier check --config examples/dossier.yml
uv run dossier build --mode full --config examples/dossier.yml
uv run dossier build --mode secure --config examples/dossier.yml
uv run dossier build --mode watermarked --config examples/dossier.yml
uv run dossier build --mode secure-watermarked --config examples/dossier.yml
```

Outputs are written to `examples/build/`.
