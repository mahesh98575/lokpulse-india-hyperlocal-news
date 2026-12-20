from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class NewsSource(Base, TimestampMixin):
    """Registry of permitted RSS/Atom, official government portal, and licensed API sources."""

    __tablename__ = "news_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(180), unique=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(180), index=True, nullable=False)
    source_type: Mapped[str] = mapped_column(String(48), index=True, nullable=False)  # rss|atom|official_gov|news_api|police|education|agriculture
    feed_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    website_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    language: Mapped[str] = mapped_column(String(12), default="en", nullable=False)  # en|te|hi|multi
    coverage_location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    coverage_scope: Mapped[str] = mapped_column(String(32), default="district", nullable=False)  # national|state|district|subdistrict
    reuse_permission: Mapped[str] = mapped_column(
        String(48), default="metadata_and_link_only", nullable=False
    )  # public_domain|summary_permitted|metadata_and_link_only|licensed_api
    license_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_official: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reliability_tier: Mapped[str] = mapped_column(String(24), default="standard", nullable=False)  # official|established|regional|community
    fetch_interval_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    etag: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_modified: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    coverage_location = relationship("Location")
    articles = relationship("Article", back_populates="source")
