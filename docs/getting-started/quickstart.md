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

# Secure dossier with watermark
uv run dossier build --mode watermarked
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
