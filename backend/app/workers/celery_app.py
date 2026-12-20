"""
Celery + Redis worker configuration for scheduled news ingestion and daily digests.
Requires Redis and the optional dependencies in requirements-prod.txt.
"""

from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "lokpulse",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    beat_schedule={
        "ingest-breaking-feeds-every-10m": {
            "task": "app.workers.celery_app.ingest_due_sources",
            "schedule": 600.0,
            "args": (10,),
        },
        "ingest-regular-feeds-every-30m": {
            "task": "app.workers.celery_app.ingest_due_sources",
            "schedule": 1800.0,
            "args": (30,),
        },
        "ingest-gov-portals-every-60m": {
            "task": "app.workers.celery_app.ingest_due_sources",
            "schedule": 3600.0,
            "args": (60,),
        },
        "prepare-daily-district-digests": {
            "task": "app.workers.celery_app.queue_daily_digests",
            "schedule": crontab(hour=7, minute=30),
        },
    },
)


@celery_app.task
def ingest_due_sources(max_interval_minutes: int = 30) -> dict:
    from app.core.database import SessionLocal
    from app.models.source import NewsSource
    from app.services.ingestion import fetch_source

    db = SessionLocal()
    try:
        sources = (
            db.query(NewsSource)
            .filter(NewsSource.is_active == True, NewsSource.fetch_interval_minutes <= max_interval_minutes)  # noqa: E712
            .all()
        )
        results = [fetch_source(db, src) for src in sources if src.feed_url]
        return {"processed": len(results), "results": results}
    finally:
        db.close()


@celery_app.task
def queue_daily_digests() -> dict:
    """Queues optional daily email digests only for users who explicitly opted in."""
    from app.core.database import SessionLocal
    from app.models.user import UserPreference

    db = SessionLocal()
    try:
        opted_in = db.query(UserPreference).filter(UserPreference.daily_digest_enabled == True).count()  # noqa: E712
        return {"opted_in_users": opted_in, "status": "scheduled_console_mode"}
    finally:
        db.close()
