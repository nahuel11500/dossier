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

### Quick Start

```bash
# Create a starter config
dossier init

# Validate files
dossier check --config dossier.yml

# Build a full dossier with watermark
dossier build --mode watermarked

# Build a secure dossier with watermark
dossier build --mode secure-watermarked
```

## 📖 Documentation

Visit the documentation for detailed guides.

- [Installation](getting-started/installation.md)
- [Quick Start](getting-started/quickstart.md)
- [Configuration](getting-started/configuration.md)
- [Development Guide](development.md)
- [Deployment](deployment.md)
