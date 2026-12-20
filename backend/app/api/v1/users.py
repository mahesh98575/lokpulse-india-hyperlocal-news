from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.serializers import serialize_user, serialize_user_preferences
from app.core.database import get_db
from app.models.location import Location
from app.models.user import User, UserFollowedLocation, UserPreference
from app.schemas import UserOut, UserPreferenceOut, UserPreferenceUpdate, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return serialize_user(db, current_user)


@router.patch("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    db.commit()
    db.refresh(current_user)
    return serialize_user(db, current_user)


@router.get("/preferences", response_model=UserPreferenceOut)
def get_preferences(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return serialize_user_preferences(db, current_user)


@router.patch("/preferences", response_model=UserPreferenceOut)
def update_preferences(
    payload: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = current_user.preferences
    if prefs is None:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)
        db.flush()

    if payload.preferred_language is not None:
        prefs.preferred_language = payload.preferred_language
    if payload.home_state_id is not None:
        loc = db.query(Location).filter(Location.id == payload.home_state_id, Location.level == "state").first()
        if not loc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid home_state_id.")
        prefs.home_state_id = loc.id
    if payload.home_district_id is not None:
        loc = db.query(Location).filter(Location.id == payload.home_district_id, Location.level == "district").first()
        if not loc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid home_district_id.")
        if prefs.home_state_id and loc.parent_id != prefs.home_state_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected home_district_id does not belong to the selected home_state_id.",
            )
        prefs.home_district_id = loc.id
    if payload.home_subdistrict_id is not None:
        loc = db.query(Location).filter(
            Location.id == payload.home_subdistrict_id,
            Location.level.in_(["subdistrict", "town", "village"]),
        ).first()
        if not loc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid home_subdistrict_id.")
        if prefs.home_district_id and loc.parent_id != prefs.home_district_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected home_subdistrict_id does not belong to the selected home_district_id.",
            )
        prefs.home_subdistrict_id = loc.id
    if payload.preferred_categories is not None:
        prefs.preferred_categories = list(dict.fromkeys([c.strip().lower() for c in payload.preferred_categories if c.strip()]))
    if payload.daily_digest_enabled is not None:
        prefs.daily_digest_enabled = payload.daily_digest_enabled
    if payload.daily_digest_time is not None:
        prefs.daily_digest_time = payload.daily_digest_time
    if payload.breaking_alerts_enabled is not None:
        prefs.breaking_alerts_enabled = payload.breaking_alerts_enabled
    if payload.followed_story_alerts_enabled is not None:
        prefs.followed_story_alerts_enabled = payload.followed_story_alerts_enabled
    if payload.notification_categories is not None:
        prefs.notification_categories = list(dict.fromkeys(payload.notification_categories))

    if payload.followed_location_ids is not None:
        db.query(UserFollowedLocation).filter(UserFollowedLocation.user_id == current_user.id).delete()
        valid_ids = {
            row.id
            for row in db.query(Location.id).filter(Location.id.in_(payload.followed_location_ids)).all()
        }
        for loc_id in valid_ids:
            db.add(UserFollowedLocation(user_id=current_user.id, location_id=loc_id))

    if payload.complete_onboarding:
        current_user.onboarding_completed = True

    db.commit()
    db.refresh(current_user)
    return serialize_user_preferences(db, current_user)
