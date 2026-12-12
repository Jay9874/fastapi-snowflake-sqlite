from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.db.engine import dispose_engine, get_engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize resources on startup and cleanly dispose DB pools on shutdown."""
    settings = get_settings()
    configure_logging(settings.log_level)
    get_engine()
    try:
        yield
    finally:
        dispose_engine()


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory for creating the FastAPI instance."""
    resolved_settings = settings or get_settings()

    application = FastAPI(
        title=resolved_settings.app_name,
        debug=resolved_settings.debug,
        version="0.1.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_v1_router, prefix=resolved_settings.api_v1_prefix)

    @application.get("/", tags=["Root"], include_in_schema=False)
    def root() -> dict[str, str]:
        return {
            "service": resolved_settings.app_name,
            "docs": "/docs",
            "health": f"{resolved_settings.api_v1_prefix}/health",
        }

    return application


app = create_app()
