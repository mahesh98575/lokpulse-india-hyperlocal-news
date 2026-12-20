from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.models.article import Article
from app.models.verification import NewsClaim, VerificationReport
from app.schemas import ClaimOut, EvidenceOut, VerificationReportOut

router = APIRouter(tags=["Verification (TrustLayer)"])


@router.get("/news/{article_id}/verification", response_model=VerificationReportOut)
def get_article_verification(article_id: int, db: Session = Depends(get_db)):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found.")

    report = (
        db.query(VerificationReport)
        .options(joinedload(VerificationReport.evidence))
        .filter(VerificationReport.article_id == article_id)
        .first()
    )
    claims = db.query(NewsClaim).filter(NewsClaim.article_id == article_id).all()

    if not report:
        return VerificationReportOut(
            article_id=article_id,
            status=article.verification_status,
            independent_source_count=1,
            methodology_note="No detailed verification report attached yet. Single source record.",
            unresolved_questions="Independent corroboration pending.",
            claims=[ClaimOut.model_validate(c) for c in claims],
            evidence=[],
        )

    return VerificationReportOut(
        article_id=article_id,
        status=report.status,
        independent_source_count=report.independent_source_count,
        methodology_note=report.methodology_note,
        unresolved_questions=report.unresolved_questions,
        conflicting_info=report.conflicting_info,
        verified_at=report.verified_at,
        claims=[ClaimOut.model_validate(c) for c in claims],
        evidence=[
            EvidenceOut(
                id=ev.id,
                claim_id=ev.claim_id,
                source_name=ev.source_name,
                source_url=ev.source_url,
                stance=ev.stance,
                excerpt=ev.excerpt,
                is_official=bool(ev.is_official),
            )
            for ev in report.evidence
        ],
    )
