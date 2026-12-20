from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_one_time_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.user import AuthToken, User, UserPreference
from app.schemas import (
    AuthResponse,
    LoginRequest,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    RefreshRequest,
    RegisterRequest,
    UserOut,
    VerifyEmailRequest,
)
from app.api.deps import get_current_user
from app.api.v1.serializers import serialize_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(User.id).filter(User.email == email).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role="reader",
        is_active=True,
        is_email_verified=False,
        onboarding_completed=False,
    )
    db.add(user)
    db.flush()

    prefs = UserPreference(user_id=user.id, preferred_language="en", preferred_categories=[])
    db.add(prefs)

    # Create email verification token (architecture ready for SMTP delivery)
    _, verify_hash = generate_one_time_token()
    db.add(
        AuthToken(
            user_id=user.id,
            token_type="email_verify",
            token_hash=verify_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
    )

    access = create_access_token(str(user.id), role=user.role)
    raw_refresh, refresh_hash, refresh_exp = create_refresh_token(str(user.id))
    db.add(
        AuthToken(
            user_id=user.id,
            token_type="refresh",
            token_hash=refresh_hash,
            expires_at=refresh_exp,
        )
    )
    db.commit()
    db.refresh(user)
    return AuthResponse(access_token=access, refresh_token=raw_refresh, user=serialize_user(db, user))


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled.")

    user.last_login_at = datetime.now(timezone.utc)
    access = create_access_token(str(user.id), role=user.role)
    raw_refresh, refresh_hash, refresh_exp = create_refresh_token(str(user.id))
    db.add(
        AuthToken(
            user_id=user.id,
            token_type="refresh",
            token_hash=refresh_hash,
            expires_at=refresh_exp,
        )
    )
    db.commit()
    db.refresh(user)
    return AuthResponse(access_token=access, refresh_token=raw_refresh, user=serialize_user(db, user))


@router.post("/refresh", response_model=AuthResponse)
def refresh_tokens(payload: RefreshRequest, db: Session = Depends(get_db)):
    digest = hash_token(payload.refresh_token)
    now = datetime.now(timezone.utc)
    token_row = (
        db.query(AuthToken)
        .filter(
            AuthToken.token_hash == digest,
            AuthToken.token_type == "refresh",
            AuthToken.revoked_at.is_(None),
        )
        .first()
    )
    if not token_row or token_row.expires_at.replace(tzinfo=timezone.utc) < now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token.")

    user = db.query(User).filter(User.id == token_row.user_id, User.is_active == True).first()  # noqa: E712
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")

    token_row.revoked_at = now
    access = create_access_token(str(user.id), role=user.role)
    raw_refresh, refresh_hash, refresh_exp = create_refresh_token(str(user.id))
    db.add(
        AuthToken(
            user_id=user.id,
            token_type="refresh",
            token_hash=refresh_hash,
            expires_at=refresh_exp,
        )
    )
    db.commit()
    return AuthResponse(access_token=access, refresh_token=raw_refresh, user=serialize_user(db, user))


@router.post("/logout")
def logout(
    payload: RefreshRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    if payload and payload.refresh_token:
        digest = hash_token(payload.refresh_token)
        row = (
            db.query(AuthToken)
            .filter(
                AuthToken.token_hash == digest,
                AuthToken.user_id == current_user.id,
                AuthToken.token_type == "refresh",
            )
            .first()
        )
        if row:
            row.revoked_at = now
    else:
        db.query(AuthToken).filter(
            AuthToken.user_id == current_user.id,
            AuthToken.token_type == "refresh",
            AuthToken.revoked_at.is_(None),
        ).update({"revoked_at": now})
    db.commit()
    return {"message": "Logged out successfully."}


@router.post("/verify-email/confirm")
def confirm_email_verification(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    digest = hash_token(payload.token)
    now = datetime.now(timezone.utc)
    row = (
        db.query(AuthToken)
        .filter(
            AuthToken.token_hash == digest,
            AuthToken.token_type == "email_verify",
            AuthToken.revoked_at.is_(None),
        )
        .first()
    )
    if not row or row.expires_at.replace(tzinfo=timezone.utc) < now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired verification token.")
    user = db.query(User).filter(User.id == row.user_id).first()
    if user:
        user.is_email_verified = True
    row.revoked_at = now
    db.commit()
    return {"message": "Email verified."}


@router.post("/password-reset/request")
def request_password_reset(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    # Always return generic message to prevent email enumeration
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if user:
        _, reset_hash = generate_one_time_token()
        db.add(
            AuthToken(
                user_id=user.id,
                token_type="password_reset",
                token_hash=reset_hash,
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            )
        )
        db.commit()
    return {
        "message": "If an account exists for that email, password reset instructions have been queued.",
        "email_delivery": "Configure SMTP settings in .env to deliver reset emails in production.",
    }


@router.post("/password-reset/confirm")
def confirm_password_reset(payload: PasswordResetConfirmRequest, db: Session = Depends(get_db)):
    digest = hash_token(payload.token)
    now = datetime.now(timezone.utc)
    row = (
        db.query(AuthToken)
        .filter(
            AuthToken.token_hash == digest,
            AuthToken.token_type == "password_reset",
            AuthToken.revoked_at.is_(None),
        )
        .first()
    )
    if not row or row.expires_at.replace(tzinfo=timezone.utc) < now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token.")
    user = db.query(User).filter(User.id == row.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    user.password_hash = hash_password(payload.new_password)
    row.revoked_at = now
    db.commit()
    return {"message": "Password updated successfully."}
