# Quick Start

This guide will help you build your first dossier.

## Initialize a Config

```bash
uv run dossier init
```

Edit `dossier.yml` to match your folder structure.

## Validate Your Files

```bash
uv run dossier check --config dossier.yml
```

## Build Outputs

```bash
# Full dossier
uv run dossier build --mode full

# Secure dossier (excludes sensitive files)
uv run dossier build --mode secure

# Full dossier with watermark
uv run dossier build --mode watermarked

# Secure dossier with watermark
uv run dossier build --mode secure-watermarked
```

## Example Dossier

You can try the included example dossier:

```bash
uv run dossier check --config examples/dossier.yml
uv run dossier build --mode full --config examples/dossier.yml
uv run dossier build --mode watermarked --config examples/dossier.yml
uv run dossier build --mode secure --config examples/dossier.yml
uv run dossier build --mode secure-watermarked --config examples/dossier.yml
```

## Running Tests

```bash
# Run all tests with coverage
just test

# Run only unit tests
just test-unit

# Quick test run (no coverage)
just test-quick
```

## Code Quality

```bash
# Lint and auto-fix
just lint

# Format code
just format

# Type check
just typecheck

# Run all quality checks
just check

# Run everything (quality + tests)
just check-all
```

## Next Steps

- [Configuration](configuration.md) - Customize your dossier structure
- [Deployment](../deployment.md) - Run with Docker
