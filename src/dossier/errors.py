"""Custom exceptions for the dossier package."""


class DossierError(Exception):
    """Base class for dossier-related errors."""


class ConfigError(DossierError):
    """Raised when the configuration file is invalid."""


class BuildError(DossierError):
    """Raised when a dossier build fails."""
