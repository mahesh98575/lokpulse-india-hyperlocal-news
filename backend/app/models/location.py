from sqlalchemy import Boolean, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Location(Base, TimestampMixin):
    """
    Canonical India-first geographical hierarchy aligned with India's
    Local Government Directory (LGD) identifiers.

    Supported levels: country -> state -> district -> subdistrict (mandal/tehsil) -> town | village.
    PostGIS geometry column (`geom`) can be added in PostgreSQL deployments via migration;
    latitude/longitude and optional GeoJSON boundary references are stored directly here.
    """

    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lgd_code: Mapped[str | None] = mapped_column(String(32), unique=True, index=True, nullable=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    name_te: Mapped[str | None] = mapped_column(String(160), nullable=True)
    level: Mapped[str] = mapped_column(String(24), index=True, nullable=False)  # country|state|district|subdistrict|town|village
    iso_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("locations.id", ondelete="SET NULL"), index=True, nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    geojson_source: Mapped[str | None] = mapped_column(String(255), nullable=True)
    boundary_license: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_launch_region: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    aliases: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    parent: Mapped["Location | None"] = relationship("Location", remote_side=[id], back_populates="children")
    children: Mapped[list["Location"]] = relationship("Location", back_populates="parent")

    __table_args__ = (
        Index("ix_locations_level_parent", "level", "parent_id"),
    )
