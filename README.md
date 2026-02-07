# Dossier
# Dossier

Build rental application PDF dossiers from a simple YAML config.

## ✨ Features

- **🧾 YAML-driven** - Keep your dossier structure in one config file
- **📄 Pure Python PDF build** - No external binaries required
- **🔒 Secure mode** - Exclude sensitive files
- **🖊️ Watermarking** - Add a repeated confidential watermark
- **📑 Separators** - Optional section covers with document lists
- **⌨️ Typer CLI** - Simple, discoverable commands
- **🐳 Docker-ready** - Run without local installs

## 🚀 Quick Start

```bash
# Install dependencies
just install

# Create a starter config
uv run dossier init

# Validate files
uv run dossier check --config dossier.yml

# Build a full dossier with watermark
uv run dossier build --mode watermarked

# Build a secure dossier with watermark
uv run dossier build --mode secure-watermarked
```

## 📁 Project Structure

```
dossier/
├── src/dossier/            # Dossier package
│   ├── cli.py              # Typer CLI
│   ├── builder.py          # PDF build logic
│   ├── config.py           # YAML config handling
│   ├── separators.py       # Separator pages
│   └── watermark.py        # Watermark generation
├── tests/                  # Test suite
├── docs/                   # MkDocs documentation
├── pyproject.toml          # Project configuration
├── justfile                # Task automation
├── Containerfile           # Container build
└── AGENTS.md               # OpenCode instructions
```

## 🐳 Container

```bash
# Build the container
just container-build

# Run the container
just container-run

# Or manually
docker build -f Containerfile -t dossier:latest .
docker run --rm -v "$PWD:/work" -w /work dossier:latest build --config dossier.yml
```

## 🧰 Example Dossier

An example dossier lives in `examples/` so you can try the CLI immediately:

```bash
uv run dossier check --config examples/dossier.yml
uv run dossier build --mode full --config examples/dossier.yml
uv run dossier build --mode watermarked --config examples/dossier.yml
uv run dossier build --mode secure --config examples/dossier.yml
uv run dossier build --mode secure-watermarked --config examples/dossier.yml
```

## 📖 Documentation

```bash
# Serve documentation locally
just docs

# Build documentation
just docs-build
```

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Commit Convention

This project uses [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

# Examples
feat(dossier): add yaml validation
fix(cli): handle missing config file gracefully
docs(readme): update installation steps
```

**Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`
