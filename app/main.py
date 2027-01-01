"""Application entry point: builds the FastAPI app that serves the RoundOne API."""

from fastapi import FastAPI

from app import __version__
from app.api.routes import health
from app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the FastAPI application.

    Settings are injected rather than imported so tests can build an app against a
    fixed configuration without touching the environment.
    """
    settings = settings or get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        summary="Daily placement briefs: what opened, what closes, what to do today.",
    )
    app.state.settings = settings
    app.include_router(health.router)
    return app


app = create_app()
