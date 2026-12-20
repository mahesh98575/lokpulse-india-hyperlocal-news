from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_editor
from app.core.database import get_db
from app.core.security import sanitize_untrusted_text
from app.models.engagement import LocalIssue
from app.models.location import Location
from app.models.user import User
from app.schemas import LocalIssueCreate, LocalIssueOut

router = APIRouter(prefix="/issues", tags=["Local Issues Tracker"])


@router.get("", response_model=list[LocalIssueOut])
def list_issues(
    location_id: int | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = (
        db.query(LocalIssue)
        .options(joinedload(LocalIssue.location))
        .filter(LocalIssue.status.in_(["open", "acknowledged", "in_progress", "resolved"]))
    )
    if location_id:
        query = query.filter(LocalIssue.location_id == location_id)
    if category:
        query = query.filter(LocalIssue.category == category)
    rows = query.order_by(LocalIssue.created_at.desc()).limit(50).all()
    return [
        LocalIssueOut(
            id=r.id,
            location_id=r.location_id,
            location_name=r.location.name if r.location else None,
            location_name_te=r.location.name_te if r.location else None,
            category=r.category,
            title=r.title,
            description=r.description,
            status=r.status,
            is_demo=r.is_demo,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.get("/pending", response_model=list[LocalIssueOut])
def list_pending_issues(
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(LocalIssue)
        .options(joinedload(LocalIssue.location))
        .filter(LocalIssue.status == "pending_moderation")
        .order_by(LocalIssue.created_at.desc())
        .all()
    )
    return [
        LocalIssueOut(
            id=r.id,
            location_id=r.location_id,
            location_name=r.location.name if r.location else None,
            location_name_te=r.location.name_te if r.location else None,
            category=r.category,
            title=r.title,
            description=r.description,
            status=r.status,
            is_demo=r.is_demo,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.get("/mine", response_model=list[LocalIssueOut])
def list_my_issues(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(LocalIssue)
        .options(joinedload(LocalIssue.location))
        .filter(LocalIssue.reporter_id == current_user.id)
        .order_by(LocalIssue.created_at.desc())
        .all()
    )
    return [
        LocalIssueOut(
            id=r.id,
            location_id=r.location_id,
            location_name=r.location.name if r.location else None,
            location_name_te=r.location.name_te if r.location else None,
            category=r.category,
            title=r.title,
            description=r.description,
            status=r.status,
            is_demo=r.is_demo,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.post("", response_model=LocalIssueOut, status_code=status.HTTP_201_CREATED)
def submit_issue(
    payload: LocalIssueCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    loc = db.query(Location).filter(Location.id == payload.location_id).first()
    if not loc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid location_id.")

    # New resident reports always enter moderation queue (privacy & anti-defamation safeguard)
    issue = LocalIssue(
        reporter_id=current_user.id,
        location_id=loc.id,
        category=payload.category,
        title=sanitize_untrusted_text(payload.title, max_length=200),
        description=sanitize_untrusted_text(payload.description, max_length=2000),
        status="pending_moderation",
        is_demo=False,
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return LocalIssueOut(
        id=issue.id,
        location_id=issue.location_id,
        location_name=loc.name,
        location_name_te=loc.name_te,
        category=issue.category,
        title=issue.title,
        description=issue.description,
        status=issue.status,
        is_demo=issue.is_demo,
        created_at=issue.created_at,
    )


@router.post("/{issue_id}/moderate")
def moderate_issue(
    issue_id: int,
    new_status: str = Query(pattern="^(open|acknowledged|in_progress|resolved|rejected)$"),
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    issue = db.query(LocalIssue).filter(LocalIssue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issue not found.")
    issue.status = new_status
    db.commit()
    return {"id": issue.id, "status": issue.status}
