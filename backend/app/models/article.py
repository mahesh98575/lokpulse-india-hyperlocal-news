from datetime import datetime
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Article(Base, TimestampMixin):
    """
    Core article record storing permitted metadata, original publisher link,
    and concise summary. Full copyrighted article text is NOT stored unless
    explicitly permitted by the source's reuse policy.
    """

    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(ForeignKey("news_sources.id", ondelete="RESTRICT"), index=True, nullable=False)
    event_id: Mapped[int | None] = mapped_column(ForeignKey("news_events.id", ondelete="SET NULL"), index=True, nullable=True)

    canonical_url: Mapped[str] = mapped_column(String(1024), unique=True, nullable=False)
    original_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    external_guid: Mapped[str | None] = mapped_column(String(512), index=True, nullable=True)

    original_language: Mapped[str] = mapped_column(String(12), default="en", nullable=False)
    headline: Mapped[str] = mapped_column(String(400), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True, default="general", nullable=False)
    secondary_categories: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    content_kind: Mapped[str] = mapped_column(
        String(48), default="news", nullable=False
    )  # news|gov_notice|scheme|job|scholarship|agriculture|infrastructure

    # Verification & editorial status (never an opaque AI truth score)
    verification_status: Mapped[str] = mapped_column(
        String(32), index=True, default="unverified", nullable=False
    )  # officially_confirmed|corroborated|partially_verified|unverified|disputed|false_claim
    editorial_status: Mapped[str] = mapped_column(
        String(32), index=True, default="published", nullable=False
    )  # published|hold_for_review|rejected|needs_evidence
    is_sensitive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    is_breaking: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Local impact & metadata
    publisher_name: Mapped[str] = mapped_column(String(180), nullable=False)
    author: Mapped[str | None] = mapped_column(String(180), nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    entities_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    impact_summary_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    content_hash: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    source = relationship("NewsSource", back_populates="articles")
    event = relationship("NewsEvent", back_populates="articles")
    locations: Mapped[list["ArticleLocation"]] = relationship(
        "ArticleLocation", back_populates="article", cascade="all, delete-orphan"
    )
    translations: Mapped[list["ArticleTranslation"]] = relationship(
        "ArticleTranslation", back_populates="article", cascade="all, delete-orphan"
    )
    images: Mapped[list["ArticleImage"]] = relationship(
        "ArticleImage", back_populates="article", cascade="all, delete-orphan"
    )
    corrections: Mapped[list["ArticleCorrection"]] = relationship(
        "ArticleCorrection", back_populates="article", cascade="all, delete-orphan"
    )
    verification_report = relationship(
        "VerificationReport", back_populates="article", uselist=False, cascade="all, delete-orphan"
    )
    audio_assets = relationship("AudioAsset", back_populates="article", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_articles_status_published", "editorial_status", "published_at"),
    )


class ArticleLocation(Base, TimestampMixin):
    __tablename__ = "article_locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True, nullable=False)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id", ondelete="CASCADE"), index=True, nullable=False)
    relation_type: Mapped[str] = mapped_column(String(24), default="primary_event", nullable=False)  # primary_event|secondary|mentioned
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    article = relationship("Article", back_populates="locations")
    location = relationship("Location")

    __table_args__ = (
        UniqueConstraint("article_id", "location_id", "relation_type", name="uq_article_location_relation"),
    )


class ArticleTranslation(Base, TimestampMixin):
    """Separate record per language so original articles are never overwritten."""

    __tablename__ = "article_translations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True, nullable=False)
    language: Mapped[str] = mapped_column(String(12), index=True, nullable=False)  # en|te|...
    headline: Mapped[str] = mapped_column(String(400), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    impact_summary_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), default="manual", nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    article = relationship("Article", back_populates="translations")

    __table_args__ = (UniqueConstraint("article_id", "language", name="uq_article_translation_lang"),)


class ArticleImage(Base, TimestampMixin):
    __tablename__ = "article_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True, nullable=False)
    image_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    alt_text: Mapped[str | None] = mapped_column(String(300), nullable=True)
    attribution: Mapped[str | None] = mapped_column(String(255), nullable=True)
    license_status: Mapped[str] = mapped_column(String(48), default="unverified_do_not_display", nullable=False)  # permitted|official_public|unverified_do_not_display
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    article = relationship("Article", back_populates="images")


class ArticleCorrection(Base, TimestampMixin):
    """Immutable correction/update log so material changes are never silently overwritten."""

    __tablename__ = "article_corrections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True, nullable=False)
    field_changed: Mapped[str] = mapped_column(String(64), nullable=False)
    previous_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    new_value: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    editor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    article = relationship("Article", back_populates="corrections")
