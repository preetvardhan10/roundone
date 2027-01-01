"""Run the API with ``python -m app``."""

import uvicorn

from app.core.config import get_settings
from app.core.logging import configure_logging


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        log_config=None,  # keep our JSON handler instead of uvicorn's plain one
    )


if __name__ == "__main__":
    main()
