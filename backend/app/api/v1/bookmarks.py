from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.api.v1.serializers import serialize_article_card
from app.core.database import get_db
from app.models.article import Article, ArticleLocation
from app.models.engagement import UserBookmark
from app.models.user import User
from app.schemas import BookmarkCreate, BookmarkOut

router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@router.get("", response_model=list[BookmarkOut])
def list_bookmarks(
    lang: str = Query(default="en", pattern="^(en|te)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(UserBookmark)
        .options(
            joinedload(UserBookmark.article).joinedload(Article.translations),
            joinedload(UserBookmark.article).joinedload(Article.images),
            joinedload(UserBookmark.article).joinedload(Article.locations).joinedload(ArticleLocation.location),
        )
        .filter(UserBookmark.user_id == current_user.id)
        .order_by(UserBookmark.created_at.desc())
        .all()
    )
    bm_ids = {r.article_id for r in rows}
    return [
        BookmarkOut(
            article_id=r.article_id,
            created_at=r.created_at,
            article=serialize_article_card(r.article, lang=lang, bookmarked_ids=bm_ids),
        )
        for r in rows
        if r.article
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def add_bookmark(
    payload: BookmarkCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.query(Article.id).filter(Article.id == payload.article_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found.")
    existing = (
        db.query(UserBookmark)
        .filter(UserBookmark.user_id == current_user.id, UserBookmark.article_id == payload.article_id)
        .first()
    )
    if not existing:
        db.add(UserBookmark(user_id=current_user.id, article_id=payload.article_id))
        db.commit()
    return {"message": "Article bookmarked.", "article_id": payload.article_id}


@router.delete("/{article_id}")
def delete_bookmark(
    article_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(UserBookmark).filter(
        UserBookmark.user_id == current_user.id, UserBookmark.article_id == article_id
    ).delete()
    db.commit()
    return {"message": "Bookmark removed.", "article_id": article_id}
