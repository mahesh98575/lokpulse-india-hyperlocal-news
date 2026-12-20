from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.article import Article, ArticleLocation
from app.models.location import Location
from app.schemas import LocationBrief, LocationDetail

router = APIRouter(prefix="/locations", tags=["Locations"])


def _article_count_for_location(db: Session, loc_id: int) -> int:
    return (
        db.query(func.count(func.distinct(ArticleLocation.article_id)))
        .join(Article, Article.id == ArticleLocation.article_id)
        .filter(ArticleLocation.location_id == loc_id, Article.editorial_status == "published")
        .scalar()
        or 0
    )


def _to_detail(db: Session, loc: Location) -> LocationDetail:
    child_count = db.query(func.count(Location.id)).filter(Location.parent_id == loc.id, Location.is_active == True).scalar() or 0  # noqa: E712
    return LocationDetail(
        id=loc.id,
        lgd_code=loc.lgd_code,
        slug=loc.slug,
        name=loc.name,
        name_te=loc.name_te,
        level=loc.level,
        iso_code=loc.iso_code,
        parent_id=loc.parent_id,
        latitude=loc.latitude,
        longitude=loc.longitude,
        geojson_source=loc.geojson_source,
        boundary_license=loc.boundary_license,
        is_launch_region=loc.is_launch_region,
        aliases=loc.aliases or [],
        metadata_json=loc.metadata_json or {},
        child_count=child_count,
        article_count=_article_count_for_location(db, loc.id),
    )


@router.get("/states", response_model=list[LocationDetail])
def list_states(db: Session = Depends(get_db)):
    states = (
        db.query(Location)
        .filter(Location.level == "state", Location.is_active == True)  # noqa: E712
        .order_by(Location.is_launch_region.desc(), Location.name.asc())
        .all()
    )
    return [_to_detail(db, s) for s in states]


@router.get("/states/{state_id}/districts", response_model=list[LocationDetail])
def list_districts_for_state(state_id: str, db: Session = Depends(get_db)):
    if state_id.isdigit():
        state = db.query(Location).filter(Location.id == int(state_id), Location.level == "state").first()
    else:
        state = db.query(Location).filter(Location.slug == state_id.lower(), Location.level == "state").first()
    if not state:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="State not found.")
    districts = (
        db.query(Location)
        .filter(Location.parent_id == state.id, Location.level == "district", Location.is_active == True)  # noqa: E712
        .order_by(Location.is_launch_region.desc(), Location.name.asc())
        .all()
    )
    return [_to_detail(db, d) for d in districts]


@router.get("/districts/{district_id}")
def get_district_detail(district_id: str, db: Session = Depends(get_db)):
    if district_id.isdigit():
        district = db.query(Location).filter(Location.id == int(district_id), Location.level == "district").first()
    else:
        district = db.query(Location).filter(Location.slug == district_id.lower(), Location.level == "district").first()
    if not district:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="District not found.")

    state = db.query(Location).filter(Location.id == district.parent_id).first() if district.parent_id else None
    subdistricts = (
        db.query(Location)
        .filter(Location.parent_id == district.id, Location.is_active == True)  # noqa: E712
        .order_by(Location.name.asc())
        .all()
    )
    return {
        "district": _to_detail(db, district),
        "state": LocationBrief.model_validate(state) if state else None,
        "subdistricts": [_to_detail(db, sd) for sd in subdistricts],
    }


@router.get("/search", response_model=list[LocationBrief])
def search_locations(
    q: str = Query(min_length=1, max_length=100),
    level: str | None = Query(default=None),
    parent_id: int | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    term = f"%{q.strip()}%"
    query = db.query(Location).filter(
        Location.is_active == True,  # noqa: E712
        or_(
            Location.name.ilike(term),
            Location.name_te.ilike(term),
            Location.slug.ilike(term),
            Location.lgd_code.ilike(term),
        ),
    )
    if level:
        query = query.filter(Location.level == level)
    if parent_id:
        query = query.filter(Location.parent_id == parent_id)
    results = query.order_by(Location.is_launch_region.desc(), Location.name.asc()).limit(limit).all()
    return [LocationBrief.model_validate(loc) for loc in results]
