from sqlalchemy.orm import Session

from app.models.article import Article, ArticleLocation
from app.models.engagement import UserBookmark
from app.models.location import Location
from app.models.user import User, UserFollowedLocation, UserPreference
from app.schemas import (
    ArticleCardOut,
    ArticleImageOut,
    ArticleLocationOut,
    LocationBrief,
    UserOut,
    UserPreferenceOut,
    UserPreferenceUpdate,
)


def serialize_user_preferences(db: Session, user: User) -> UserPreferenceOut:
    prefs = user.preferences
    if prefs is None:
        prefs = UserPreference(user_id=user.id, preferred_language="en", preferred_categories=[])
        db.add(prefs)
        db.commit()
        db.refresh(prefs)

    followed_ids = [
        row.location_id
        for row in db.query(UserFollowedLocation).filter(UserFollowedLocation.user_id == user.id).all()
    ]
    return UserPreferenceOut(
        preferred_language=prefs.preferred_language,
        home_state_id=prefs.home_state_id,
        home_district_id=prefs.home_district_id,
        home_subdistrict_id=prefs.home_subdistrict_id,
        preferred_categories=prefs.preferred_categories or [],
        daily_digest_enabled=prefs.daily_digest_enabled,
        daily_digest_time=prefs.daily_digest_time,
        breaking_alerts_enabled=prefs.breaking_alerts_enabled,
        followed_story_alerts_enabled=prefs.followed_story_alerts_enabled,
        notification_categories=prefs.notification_categories or [],
        home_state=LocationBrief.model_validate(prefs.home_state) if prefs.home_state else None,
        home_district=LocationBrief.model_validate(prefs.home_district) if prefs.home_district else None,
        home_subdistrict=LocationBrief.model_validate(prefs.home_subdistrict) if prefs.home_subdistrict else None,
        followed_location_ids=followed_ids,
    )


def serialize_user(db: Session, user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        is_email_verified=user.is_email_verified,
        onboarding_completed=user.onboarding_completed,
        created_at=user.created_at,
        preferences=serialize_user_preferences(db, user),
    )


def serialize_article_card(
    article: Article,
    *,
    lang: str = "en",
    bookmarked_ids: set[int] | None = None,
    recommendation_reason: str | None = None,
) -> ArticleCardOut:
    headline = article.headline
    summary = article.summary
    translation_provider: str | None = None
    available_languages = [article.original_language]

    for tr in article.translations:
        if tr.language not in available_languages:
            available_languages.append(tr.language)
        if tr.language == lang:
            headline = tr.headline
            summary = tr.summary
            translation_provider = tr.provider

    primary_loc: ArticleLocationOut | None = None
    sorted_locs = sorted(
        article.locations,
        key=lambda al: (
            0 if al.relation_type == "primary_event" else 1,
            0 if al.location and al.location.level == "district" else (1 if al.location and al.location.level == "subdistrict" else 2),
        ),
    )
    if sorted_locs and sorted_locs[0].location:
        al = sorted_locs[0]
        loc = al.location
        primary_loc = ArticleLocationOut(
            location_id=loc.id,
            lgd_code=loc.lgd_code,
            slug=loc.slug,
            name=loc.name,
            name_te=loc.name_te,
            level=loc.level,
            relation_type=al.relation_type,
            confidence=al.confidence,
        )

    # Strictly display only permitted or official public images
    permitted_image: ArticleImageOut | None = None
    for img in article.images:
        if img.license_status in ("permitted", "official_public"):
            permitted_image = ArticleImageOut.model_validate(img)
            break

    return ArticleCardOut(
        id=article.id,
        event_id=article.event_id,
        original_url=article.original_url,
        original_language=article.original_language,
        headline=headline,
        summary=summary,
        category=article.category,
        content_kind=article.content_kind,
        verification_status=article.verification_status,
        editorial_status=article.editorial_status,
        is_sensitive=article.is_sensitive,
        is_demo=article.is_demo,
        is_breaking=article.is_breaking,
        publisher_name=article.publisher_name,
        published_at=article.published_at,
        available_languages=available_languages,
        primary_location=primary_loc,
        permitted_image=permitted_image,
        is_bookmarked=(article.id in bookmarked_ids) if bookmarked_ids is not None else False,
        recommendation_reason=recommendation_reason,
        translation_provider=translation_provider,
    )
