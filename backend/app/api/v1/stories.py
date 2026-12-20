from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, get_optional_user
from app.api.v1.serializers import serialize_article_card
from app.core.database import get_db
from app.models.article import Article, ArticleLocation
from app.models.story import NewsEvent, StoryUpdate, UserFollowedStory
from app.models.user import User
from app.schemas import LocationBrief, StoryOut, StoryTimelineOut, StoryUpdateOut

router = APIRouter(prefix="/stories", tags=["Stories & Timelines"])


def _to_story_out(db: Session, event: NewsEvent, followed_ids: set[int]) -> StoryOut:
    update_count = db.query(func.count(StoryUpdate.id)).filter(StoryUpdate.event_id == event.id).scalar() or 0
    return StoryOut(
        id=event.id,
        slug=event.slug,
        title=event.title,
        title_te=event.title_te,
        summary=event.summary,
        summary_te=event.summary_te,
        category=event.category,
        status=event.status,
        is_demo=event.is_demo,
        primary_location=LocationBrief.model_validate(event.primary_location) if event.primary_location else None,
        source_count=len(event.sources),
        update_count=update_count,
        is_followed=event.id in followed_ids,
        created_at=event.created_at,
        updated_at=event.updated_at,
    )


@router.get("", response_model=list[StoryOut])
def list_stories(
    followed_only: bool = Query(default=False),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    followed_ids: set[int] = set()
    if current_user:
        followed_ids = {
            r.event_id
            for r in db.query(UserFollowedStory.event_id).filter(UserFollowedStory.user_id == current_user.id).all()
        }
    query = db.query(NewsEvent).options(joinedload(NewsEvent.primary_location), joinedload(NewsEvent.sources))
    if followed_only:
        if not current_user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Login required to view followed stories.")
        query = query.filter(NewsEvent.id.in_(followed_ids or {-1}))
    events = query.order_by(NewsEvent.updated_at.desc()).all()
    return [_to_story_out(db, e, followed_ids) for e in events]


@router.get("/{story_id}", response_model=StoryTimelineOut)
def get_story(
    story_id: int,
    lang: str = Query(default="en", pattern="^(en|te)$"),
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    event = (
        db.query(NewsEvent)
        .options(
            joinedload(NewsEvent.primary_location),
            joinedload(NewsEvent.sources),
            joinedload(NewsEvent.updates),
        )
        .filter(NewsEvent.id == story_id)
        .first()
    )
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found.")

    followed_ids: set[int] = set()
    if current_user:
        followed_ids = {
            r.event_id
            for r in db.query(UserFollowedStory.event_id).filter(UserFollowedStory.user_id == current_user.id).all()
        }
    articles = (
        db.query(Article)
        .options(joinedload(Article.translations), joinedload(Article.images), joinedload(Article.locations).joinedload(ArticleLocation.location))
        .filter(Article.event_id == event.id, Article.editorial_status == "published")
        .order_by(Article.published_at.desc())
        .all()
    )
    base = _to_story_out(db, event, followed_ids)
    return StoryTimelineOut(
        **base.model_dump(),
        updates=[StoryUpdateOut.model_validate(u) for u in event.updates],
        articles=[serialize_article_card(a, lang=lang) for a in articles],
    )


@router.get("/{story_id}/timeline", response_model=list[StoryUpdateOut])
def get_story_timeline(story_id: int, db: Session = Depends(get_db)):
    event = db.query(NewsEvent.id).filter(NewsEvent.id == story_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found.")
    updates = (
        db.query(StoryUpdate)
        .filter(StoryUpdate.event_id == story_id)
        .order_by(StoryUpdate.occurred_at.asc())
        .all()
    )
    return [StoryUpdateOut.model_validate(u) for u in updates]


@router.post("/{story_id}/follow", status_code=status.HTTP_201_CREATED)
def follow_story(
    story_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not db.query(NewsEvent.id).filter(NewsEvent.id == story_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found.")
    existing = db.query(UserFollowedStory).filter(
        UserFollowedStory.user_id == current_user.id, UserFollowedStory.event_id == story_id
    ).first()
    if not existing:
        db.add(UserFollowedStory(user_id=current_user.id, event_id=story_id))
        db.commit()
    return {"message": "Following story.", "story_id": story_id}


@router.delete("/{story_id}/follow")
def unfollow_story(
    story_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(UserFollowedStory).filter(
        UserFollowedStory.user_id == current_user.id, UserFollowedStory.event_id == story_id
    ).delete()
    db.commit()
    return {"message": "Unfollowed story.", "story_id": story_id}
