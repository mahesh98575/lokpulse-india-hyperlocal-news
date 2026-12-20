from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_editor
from app.core.database import get_db
from app.core.security import validate_safe_external_url
from app.models.source import NewsSource
from app.models.user import User
from app.schemas import IngestionResultOut, NewsSourceCreate, NewsSourceOut
from app.services.ingestion import fetch_source

router = APIRouter(prefix="/sources", tags=["Sources & Ingestion"])


@router.get("", response_model=list[NewsSourceOut])
def list_sources(db: Session = Depends(get_db)):
    return db.query(NewsSource).order_by(NewsSource.is_official.desc(), NewsSource.name.asc()).all()


@router.post("", response_model=NewsSourceOut, status_code=status.HTTP_201_CREATED)
def create_source(
    payload: NewsSourceCreate,
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    if payload.feed_url:
        try:
            validate_safe_external_url(payload.feed_url)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid feed_url: {exc}") from exc

    if db.query(NewsSource.id).filter(NewsSource.name == payload.name).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Source with this name already exists.")

    src = NewsSource(**payload.model_dump(), is_active=True)
    db.add(src)
    db.commit()
    db.refresh(src)
    return src


@router.post("/{source_id}/ingest", response_model=IngestionResultOut)
def trigger_source_ingestion(
    source_id: int,
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    source = db.query(NewsSource).filter(NewsSource.id == source_id).first()
    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found.")
    result = fetch_source(db, source)
    return IngestionResultOut(
        source_id=source.id,
        source_name=source.name,
        status=result.get("status", "error"),
        fetched_items=result.get("fetched_items", 0),
        created_articles=result.get("created_articles", 0),
        skipped_duplicates=result.get("skipped_duplicates", 0),
        message=result.get("message", ""),
    )
