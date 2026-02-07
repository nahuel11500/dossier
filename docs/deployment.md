# Deployment

This guide covers running dossier using containers.

## Container Build

The project uses a multi-stage `Containerfile` optimized for production:

### Build the Image

```bash
# Using just
just container-build

# Or with docker
docker build -f Containerfile -t dossier:latest .
```

### Run locally

```bash
# Using just
just container-run

# Or directly
docker run --rm -v "$PWD:/work" -w /work dossier:latest build --config dossier.yml
```

The container runs the `dossier` CLI entrypoint.

### Container Features

- **Multi-stage build** - Smaller final image
- **Non-root user** - Security best practice
- **CLI entrypoint** - Run builds without local installs
- **uv sync** - Fast, reproducible dependency installation

## GitHub Container Registry

### Automatic Publishing

Container images can be published to GitHub Container Registry (ghcr.io).

Images are tagged with:
- `latest` - Most recent release
- `v1.2.3` - Specific version
- `v1.2` - Minor version
- `v1` - Major version

### Pull the Image

```bash
# Pull latest
docker pull ghcr.io/nahuel11500/dossier:latest

# Pull specific version
docker pull ghcr.io/nahuel11500/dossier:v1.0.0
```

### Authentication Setup

The release workflow uses GitHub's built-in `GITHUB_TOKEN` for authentication. No additional secrets are required.

#### How It Works

1. The workflow has `packages: write` permission
2. It logs in to ghcr.io using `${{ github.actor }}` and `${{ secrets.GITHUB_TOKEN }}`
3. Images are pushed to `ghcr.io/<owner>/<repo>`

#### For Forks

If you fork this repository:

1. GitHub Actions will have access to `GITHUB_TOKEN` automatically
2. Images will be published to your fork's container registry
3. No additional configuration needed

## PyPI Publishing

Packages can be published to PyPI using trusted publishing (OIDC). Update this section once your
release workflow is configured.

## Environment Variables

You can set environment variables for tooling as needed (e.g. `PYTHONWARNINGS`).
