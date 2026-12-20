from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class NewsEvent(Base, TimestampMixin):
    """Groups multiple publishers covering the same real-world event ("One Story, One Timeline")."""

    __tablename__ = "news_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(360), nullable=False)
    title_te: Mapped[str | None] = mapped_column(String(360), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    summary_te: Mapped[str | None] = mapped_column(Text, nullable=True)
    primary_location_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    category: Mapped[str] = mapped_column(String(64), index=True, default="general", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="developing", nullable=False)  # developing|ongoing|resolved
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    primary_location = relationship("Location")
    articles = relationship("Article", back_populates="event")
    sources: Mapped[list["EventSource"]] = relationship(
        "EventSource", back_populates="event", cascade="all, delete-orphan"
    )
    updates: Mapped[list["StoryUpdate"]] = relationship(
        "StoryUpdate", back_populates="event", cascade="all, delete-orphan", order_by="StoryUpdate.occurred_at.asc()"
    )


class EventSource(Base, TimestampMixin):
    __tablename__ = "event_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("news_events.id", ondelete="CASCADE"), index=True, nullable=False)
    source_id: Mapped[int] = mapped_column(ForeignKey("news_sources.id", ondelete="CASCADE"), index=True, nullable=False)
    article_id: Mapped[int | None] = mapped_column(ForeignKey("articles.id", ondelete="SET NULL"), nullable=True)
    source_url: Mapped[str] = mapped_column(String(1024), nullable=False)

    event = relationship("NewsEvent", back_populates="sources")
    source = relationship("NewsSource")

    __table_args__ = (UniqueConstraint("event_id", "source_url", name="uq_event_source_url"),)


class StoryUpdate(Base, TimestampMixin):
    __tablename__ = "story_updates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("news_events.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    title_te: Mapped[str | None] = mapped_column(String(300), nullable=True)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    details_te: Mapped[str | None] = mapped_column(Text, nullable=True)
    update_type: Mapped[str] = mapped_column(String(32), default="new_development", nullable=False)  # initial|new_development|official_update|correction
    source_name: Mapped[str] = mapped_column(String(180), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)

    event = relationship("NewsEvent", back_populates="updates")


class UserFollowedStory(Base, TimestampMixin):
    __tablename__ = "user_followed_stories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    event_id: Mapped[int] = mapped_column(ForeignKey("news_events.id", ondelete="CASCADE"), index=True, nullable=False)

    event = relationship("NewsEvent")

    __table_args__ = (UniqueConstraint("user_id", "event_id", name="uq_user_followed_story"),)
