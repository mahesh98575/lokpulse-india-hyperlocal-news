from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.services.providers import get_all_provider_statuses

router = APIRouter(tags=["Health & Meta"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "ok" if db_ok else "degraded",
        "app_name": settings.app_name,
        "app_name_te": settings.app_name_te,
        "environment": settings.environment,
        "database_connected": db_ok,
        "database_dialect": "sqlite" if settings.is_sqlite else "postgresql",
        "providers": get_all_provider_statuses(),
    }
