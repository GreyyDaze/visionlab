"""Typed errors with actionable messages."""


class VisionLabError(Exception):
    pass


class ValidationError(VisionLabError):
    """Input failed validation (path, suffix, argument)."""


class SecurityError(VisionLabError):
    """Input violated a security policy (host, path, command shape)."""


class MediaError(VisionLabError):
    """ffmpeg or image processing failed."""


class ModelError(VisionLabError):
    """Model load or generation failed (including out-of-memory)."""


class NetworkError(VisionLabError):
    """Network fetch failed or was blocked."""


class StorageError(VisionLabError):
    """Object storage upload or signed URL failed."""
