# Installation

## Prerequisites

- Python 3.14+
- [uv](https://github.com/astral-sh/uv)
- [just](https://github.com/casey/just) (optional but recommended)

=== "Cargo"
    ```bash
    cargo install just
    ```

=== "Homebrew"
    ```bash
    brew install just
    ```

=== "Arch Linux"
    ```bash
    pacman -S just
    ```

=== "apt (Debian/Ubuntu)"
    ```bash
    apt install just
    ```

=== "Windows (Scoop)"
    ```powershell
    scoop install just
    ```

See [just installation docs](https://just.systems/man/en/chapter_4.html) for more options.

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/nahuel11500/dossier.git
cd dossier
```

### 2. Install Dependencies

```bash
just install
```

That's it! This installs the CLI and dependencies.

### 3. Verify Installation

```bash
uv run dossier --help
```

You should see the `dossier` CLI help output.

## Next Steps

- [Quick Start Guide](quickstart.md) - Build your first dossier
- [Configuration](configuration.md) - YAML config reference
