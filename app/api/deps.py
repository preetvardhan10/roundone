"""Shared FastAPI dependencies."""

from fastapi import Request

from app.core.config import Settings, get_settings


def get_app_settings(request: Request) -> Settings:
    """Return the settings the running app was built with.

    ``create_app`` stores its settings on ``app.state``, so a test or a second
    deployment can build an app against a different configuration. Outside an app
    context we fall back to the process-wide settings.
    """
    return getattr(request.app.state, "settings", None) or get_settings()
