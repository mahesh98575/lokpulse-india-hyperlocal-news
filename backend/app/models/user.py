from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="reader", nullable=False)  # reader|editor|admin
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    preferences: Mapped["UserPreference | None"] = relationship(
        "UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    followed_locations: Mapped[list["UserFollowedLocation"]] = relationship(
        "UserFollowedLocation", back_populates="user", cascade="all, delete-orphan"
    )


class UserPreference(Base, TimestampMixin):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(12), default="en", nullable=False)  # en|te
    home_state_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    home_district_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    home_subdistrict_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    preferred_categories: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)

    # Notification controls (strict user opt-in defaults)
    daily_digest_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    daily_digest_time: Mapped[str] = mapped_column(String(8), default="08:00", nullable=False)  # HH:MM IST
    breaking_alerts_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    followed_story_alerts_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notification_categories: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="preferences")
    home_state = relationship("Location", foreign_keys=[home_state_id])
    home_district = relationship("Location", foreign_keys=[home_district_id])
    home_subdistrict = relationship("Location", foreign_keys=[home_subdistrict_id])


class UserFollowedLocation(Base, TimestampMixin):
    __tablename__ = "user_followed_locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id", ondelete="CASCADE"), index=True, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="followed_locations")
    location = relationship("Location")

    __table_args__ = (UniqueConstraint("user_id", "location_id", name="uq_user_followed_location"),)


class AuthToken(Base, TimestampMixin):
    """Stores hashed refresh tokens, email verification tokens, and password reset tokens."""

    __tablename__ = "auth_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    token_type: Mapped[str] = mapped_column(String(32), index=True, nullable=False)  # refresh|email_verify|password_reset
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
