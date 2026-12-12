from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlmodel import Session

from app.api.deps import SessionDep, SettingsDep
from app.db.engine import get_snowflake_engine, get_sqlite_engine

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", summary="Liveness probe")
def health_check(settings: SettingsDep) -> dict[str, str]:
    """Return basic application liveness status."""
    return {
        "status": "ok",
        "environment": settings.app_env,
        "backend": settings.db_backend,
    }


@router.get("/db", summary="Primary database connectivity readiness probe")
def database_health_check(session: SessionDep, settings: SettingsDep) -> dict[str, str]:
    """Verify live connectivity for the primary configured database."""
    try:
        session.exec(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database health check failed: {exc}",
        ) from exc

    return {
        "status": "ok",
        "backend": settings.db_backend,
        "dialect": session.bind.dialect.name if session.bind else settings.db_backend,
    }


@router.get("/databases", summary="Simultaneous SQLite & Snowflake readiness probe")
def all_databases_health_check(settings: SettingsDep) -> dict[str, dict[str, str]]:
    """Verify live connectivity to both SQLite and Snowflake independently."""
    results: dict[str, dict[str, str]] = {}

    try:
        with Session(get_sqlite_engine(settings)) as sqlite_session:
            sqlite_session.exec(text("SELECT 1"))
        results["sqlite"] = {"status": "ok"}
    except Exception as exc:
        results["sqlite"] = {"status": "error", "detail": str(exc)}

    if not settings.has_snowflake_config:
        results["snowflake"] = {"status": "not_configured"}
    else:
        try:
            with Session(get_snowflake_engine(settings)) as sf_session:
                sf_session.exec(text("SELECT 1"))
            results["snowflake"] = {"status": "ok"}
        except Exception as exc:
            results["snowflake"] = {"status": "error", "detail": str(exc)}

    return results
