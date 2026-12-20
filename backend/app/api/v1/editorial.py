from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_editor
from app.api.v1.serializers import serialize_article_card
from app.core.database import get_db
from app.models.article import Article, ArticleCorrection, ArticleLocation
from app.models.user import User
from app.models.verification import EditorialReview
from app.schemas import ArticleCardOut, CorrectionCreateRequest, EditorialDecisionRequest
from app.services.providers import get_all_provider_statuses

router = APIRouter(prefix="/editorial", tags=["Editorial"])

DECISION_TO_STATUS = {
    "publish": "published",
    "hold_for_review": "hold_for_review",
    "reject": "rejected",
    "request_evidence": "needs_evidence",
}


@router.get("/queue", response_model=list[ArticleCardOut])
def get_review_queue(
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    items = (
        db.query(Article)
        .options(
            joinedload(Article.translations),
            joinedload(Article.images),
            joinedload(Article.locations).joinedload(ArticleLocation.location),
        )
        .filter(Article.editorial_status.in_(["hold_for_review", "needs_evidence"]))
        .order_by(Article.published_at.desc())
        .all()
    )
    return [serialize_article_card(a, lang="en") for a in items]


@router.post("/articles/{article_id}/decision")
def record_editorial_decision(
    article_id: int,
    payload: EditorialDecisionRequest,
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found.")

    prev = article.editorial_status
    new_status = DECISION_TO_STATUS[payload.decision]
    article.editorial_status = new_status

    db.add(
        EditorialReview(
            article_id=article.id,
            reviewer_id=editor.id,
            decision=payload.decision,
            rationale=payload.rationale,
            previous_status=prev,
            new_status=new_status,
        )
    )
    db.commit()
    return {
        "article_id": article.id,
        "previous_status": prev,
        "new_status": new_status,
        "decision": payload.decision,
    }


@router.post("/articles/{article_id}/corrections", status_code=status.HTTP_201_CREATED)
def add_correction(
    article_id: int,
    payload: CorrectionCreateRequest,
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found.")

    previous_val = str(getattr(article, payload.field_changed, ""))
    setattr(article, payload.field_changed, payload.new_value)

    correction = ArticleCorrection(
        article_id=article.id,
        field_changed=payload.field_changed,
        previous_value=previous_val,
        new_value=payload.new_value,
        reason=payload.reason,
        editor_id=editor.id,
    )
    db.add(correction)
    db.commit()
    db.refresh(correction)
    return {"id": correction.id, "article_id": article.id, "field_changed": payload.field_changed}


@router.get("/audit-log")
def get_audit_log(
    editor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    rows = db.query(EditorialReview).order_by(EditorialReview.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "article_id": r.article_id,
            "reviewer_id": r.reviewer_id,
            "decision": r.decision,
            "rationale": r.rationale,
            "previous_status": r.previous_status,
            "new_status": r.new_status,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.get("/providers")
def get_provider_statuses(editor: User = Depends(require_editor)):
    return get_all_provider_statuses()
