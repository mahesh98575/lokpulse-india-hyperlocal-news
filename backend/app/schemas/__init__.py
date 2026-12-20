from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# -------------------- Auth & User --------------------

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class RefreshRequest(BaseModel):
    refresh_token: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirmRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=72)


class VerifyEmailRequest(BaseModel):
    token: str


class LocationBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lgd_code: str | None = None
    slug: str
    name: str
    name_te: str | None = None
    level: str
    parent_id: int | None = None
    latitude: float | None = None
    longitude: float | None = None
    is_launch_region: bool = False


class UserPreferenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    preferred_language: str = "en"
    home_state_id: int | None = None
    home_district_id: int | None = None
    home_subdistrict_id: int | None = None
    preferred_categories: list[str] = Field(default_factory=list)
    daily_digest_enabled: bool = False
    daily_digest_time: str = "08:00"
    breaking_alerts_enabled: bool = False
    followed_story_alerts_enabled: bool = True
    notification_categories: list[str] = Field(default_factory=list)
    home_state: LocationBrief | None = None
    home_district: LocationBrief | None = None
    home_subdistrict: LocationBrief | None = None
    followed_location_ids: list[int] = Field(default_factory=list)


class UserPreferenceUpdate(BaseModel):
    preferred_language: Literal["en", "te"] | None = None
    home_state_id: int | None = None
    home_district_id: int | None = None
    home_subdistrict_id: int | None = None
    preferred_categories: list[str] | None = None
    followed_location_ids: list[int] | None = None
    daily_digest_enabled: bool | None = None
    daily_digest_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    breaking_alerts_enabled: bool | None = None
    followed_story_alerts_enabled: bool | None = None
    notification_categories: list[str] | None = None
    complete_onboarding: bool | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    is_email_verified: bool
    onboarding_completed: bool
    created_at: datetime
    preferences: UserPreferenceOut | None = None


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=160)


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


# -------------------- Locations --------------------

class LocationDetail(LocationBrief):
    iso_code: str | None = None
    geojson_source: str | None = None
    boundary_license: str | None = None
    aliases: list[str] = Field(default_factory=list)
    metadata_json: dict[str, Any] = Field(default_factory=dict)
    child_count: int = 0
    article_count: int = 0


# -------------------- Articles & News --------------------

class ArticleLocationOut(BaseModel):
    location_id: int
    lgd_code: str | None = None
    slug: str
    name: str
    name_te: str | None = None
    level: str
    relation_type: str
    confidence: float


class ArticleTranslationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    language: str
    headline: str
    summary: str
    impact_summary_json: dict[str, Any] = Field(default_factory=dict)
    provider: str
    is_verified: bool


class ArticleImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_url: str
    alt_text: str | None = None
    attribution: str | None = None
    license_status: str
    is_primary: bool


class ArticleCorrectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    field_changed: str
    previous_value: str | None = None
    new_value: str
    reason: str
    created_at: datetime


class ArticleCardOut(BaseModel):
    id: int
    event_id: int | None = None
    original_url: str
    original_language: str
    headline: str
    summary: str
    category: str
    content_kind: str
    verification_status: str
    editorial_status: str
    is_sensitive: bool
    is_demo: bool
    is_breaking: bool
    publisher_name: str
    published_at: datetime
    available_languages: list[str] = Field(default_factory=list)
    primary_location: ArticleLocationOut | None = None
    permitted_image: ArticleImageOut | None = None
    is_bookmarked: bool = False
    recommendation_reason: str | None = None
    translation_provider: str | None = None


class ArticleDetailOut(ArticleCardOut):
    author: str | None = None
    secondary_categories: list[str] = Field(default_factory=list)
    locations: list[ArticleLocationOut] = Field(default_factory=list)
    translations: list[ArticleTranslationOut] = Field(default_factory=list)
    images: list[ArticleImageOut] = Field(default_factory=list)
    entities_json: dict[str, Any] = Field(default_factory=dict)
    impact_summary_json: dict[str, Any] = Field(default_factory=dict)
    corrections: list[ArticleCorrectionOut] = Field(default_factory=list)
    source_reuse_permission: str | None = None
    is_official_source: bool = False
    related_regional_articles: list[ArticleCardOut] = Field(default_factory=list)


class NewsListResponse(BaseModel):
    items: list[ArticleCardOut]
    total: int
    page: int
    page_size: int


class AskArticleRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    language: Literal["en", "te"] = "en"


class AskArticleResponse(BaseModel):
    answer: str
    grounded: bool
    provider: str
    citations: list[dict[str, str]] = Field(default_factory=list)
    note: str


# -------------------- Stories & Timelines --------------------

class StoryUpdateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    title_te: str | None = None
    details: str
    details_te: str | None = None
    update_type: str
    source_name: str
    source_url: str | None = None
    occurred_at: datetime


class StoryOut(BaseModel):
    id: int
    slug: str
    title: str
    title_te: str | None = None
    summary: str
    summary_te: str | None = None
    category: str
    status: str
    is_demo: bool
    primary_location: LocationBrief | None = None
    source_count: int = 0
    update_count: int = 0
    is_followed: bool = False
    created_at: datetime
    updated_at: datetime


class StoryTimelineOut(StoryOut):
    updates: list[StoryUpdateOut] = Field(default_factory=list)
    articles: list[ArticleCardOut] = Field(default_factory=list)


# -------------------- Verification --------------------

class ClaimOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    claim_text: str
    claim_status: str
    notes: str | None = None


class EvidenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    claim_id: int | None = None
    source_name: str
    source_url: str | None = None
    stance: str
    excerpt: str
    is_official: bool


class VerificationReportOut(BaseModel):
    article_id: int
    status: str
    independent_source_count: int
    methodology_note: str
    unresolved_questions: str | None = None
    conflicting_info: str | None = None
    verified_at: datetime | None = None
    claims: list[ClaimOut] = Field(default_factory=list)
    evidence: list[EvidenceOut] = Field(default_factory=list)


# -------------------- Bookmarks & Audio --------------------

class BookmarkCreate(BaseModel):
    article_id: int


class BookmarkOut(BaseModel):
    article_id: int
    created_at: datetime
    article: ArticleCardOut


class AudioRequest(BaseModel):
    language: Literal["en", "te"] = "en"


class AudioAssetOut(BaseModel):
    article_id: int
    language: str
    provider: str
    status: str
    public_url: str | None = None
    duration_seconds: int | None = None
    message: str | None = None


# -------------------- Sources & Editorial --------------------

class NewsSourceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    domain: str = Field(min_length=3, max_length=180)
    source_type: Literal["rss", "atom", "official_gov", "news_api", "police", "education", "agriculture"]
    feed_url: str | None = None
    website_url: str | None = None
    language: Literal["en", "te", "hi", "multi"] = "en"
    coverage_location_id: int | None = None
    coverage_scope: Literal["national", "state", "district", "subdistrict"] = "district"
    reuse_permission: Literal["public_domain", "summary_permitted", "metadata_and_link_only", "licensed_api"] = "metadata_and_link_only"
    license_notes: str | None = None
    is_official: bool = False
    reliability_tier: Literal["official", "established", "regional", "community"] = "regional"
    fetch_interval_minutes: int = Field(default=30, ge=5, le=1440)


class NewsSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    domain: str
    source_type: str
    feed_url: str | None = None
    website_url: str | None = None
    language: str
    coverage_location_id: int | None = None
    coverage_scope: str
    reuse_permission: str
    license_notes: str | None = None
    is_official: bool
    reliability_tier: str
    fetch_interval_minutes: int
    last_fetched_at: datetime | None = None
    last_error: str | None = None
    is_active: bool


class EditorialDecisionRequest(BaseModel):
    decision: Literal["publish", "hold_for_review", "reject", "request_evidence"]
    rationale: str = Field(min_length=5, max_length=1000)


class CorrectionCreateRequest(BaseModel):
    field_changed: Literal["headline", "summary", "verification_status", "category"]
    new_value: str = Field(min_length=2, max_length=2000)
    reason: str = Field(min_length=5, max_length=1000)


class IngestionResultOut(BaseModel):
    source_id: int
    source_name: str
    status: str
    fetched_items: int = 0
    created_articles: int = 0
    skipped_duplicates: int = 0
    message: str


# -------------------- Local Issues Tracker --------------------

class LocalIssueCreate(BaseModel):
    location_id: int
    category: Literal["roads", "water", "electricity", "transport", "waste", "other"]
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=15, max_length=2000)


class LocalIssueOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: int
    location_name: str | None = None
    location_name_te: str | None = None
    category: str
    title: str
    description: str
    status: str
    is_demo: bool
    created_at: datetime


# -------------------- Daily Briefing --------------------

class DailyBriefingOut(BaseModel):
    district: LocationBrief
    date: str
    language: str
    headline: str
    overview: str
    top_articles: list[ArticleCardOut] = Field(default_factory=list)
    official_notices: list[ArticleCardOut] = Field(default_factory=list)
    is_demo_included: bool = False
    audio_status: str = "unavailable_configure_tts_provider"
