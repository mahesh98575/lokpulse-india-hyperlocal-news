from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class NewsClaim(Base, TimestampMixin):
    __tablename__ = "news_claims"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True, nullable=False)
    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    claim_status: Mapped[str] = mapped_column(
        String(32), default="unverified", nullable=False
    )  # confirmed|partially_verified|unverified|disputed|false_claim
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    evidence: Mapped[list["VerificationEvidence"]] = relationship(
        "VerificationEvidence", back_populates="claim", cascade="all, delete-orphan"
    )


class VerificationReport(Base, TimestampMixin):
    __tablename__ = "verification_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="unverified", nullable=False
    )  # officially_confirmed|corroborated|partially_verified|unverified|disputed|false_claim
    independent_source_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    methodology_note: Mapped[str] = mapped_column(Text, nullable=False)
    unresolved_questions: Mapped[str | None] = mapped_column(Text, nullable=True)
    conflicting_info: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    article = relationship("Article", back_populates="verification_report")
    evidence: Mapped[list["VerificationEvidence"]] = relationship(
        "VerificationEvidence", back_populates="report", cascade="all, delete-orphan"
    )


class VerificationEvidence(Base, TimestampMixin):
    __tablename__ = "verification_evidence"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(ForeignKey("verification_reports.id", ondelete="CASCADE"), index=True, nullable=False)
    claim_id: Mapped[int | None] = mapped_column(ForeignKey("news_claims.id", ondelete="SET NULL"), nullable=True)
    source_name: Mapped[str] = mapped_column(String(180), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    stance: Mapped[str] = mapped_column(String(24), default="supports", nullable=False)  # supports|contradicts|context
    excerpt: Mapped[str] = mapped_column(Text, nullable=False)
    is_official: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    report = relationship("VerificationReport", back_populates="evidence")
    claim = relationship("NewsClaim", back_populates="evidence")


class EditorialReview(Base, TimestampMixin):
    """Audit trail of human editorial decisions and automated policy holds."""

    __tablename__ = "editorial_reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id", ondelete="CASCADE"), index=True, nullable=False)
    reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    decision: Mapped[str] = mapped_column(String(32), nullable=False)  # publish|hold_for_review|reject|request_evidence
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    previous_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    new_status: Mapped[str] = mapped_column(String(32), nullable=False)
