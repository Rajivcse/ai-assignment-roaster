import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.auth.jwt import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.exceptions import ConflictError, UnauthorizedError
from app.config import settings

logger = logging.getLogger(__name__)


def register_user(db: Session, email: str, password: str, full_name: str | None = None) -> User:
    if db.query(User).filter(User.email == email).first():
        raise ConflictError("Email already registered")
    user = User(
        email=email,
        hashed_password=hash_password(password),
        full_name=full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info("User registered: %s", email)
    return user


def login_user(db: Session, email: str, password: str) -> dict:
    user = db.query(User).filter(User.email == email, User.is_active).first()
    if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
        raise UnauthorizedError("Invalid credentials")
    return _issue_tokens(db, user)


def refresh_tokens(db: Session, refresh_token_str: str) -> dict:
    payload = decode_token(refresh_token_str)
    if not payload or payload.get("type") != "refresh":
        raise UnauthorizedError("Invalid refresh token")
    token_record = (
        db.query(RefreshToken)
        .filter(RefreshToken.token == refresh_token_str, ~RefreshToken.revoked)
        .first()
    )
    if not token_record or token_record.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise UnauthorizedError("Refresh token expired or revoked")
    token_record.revoked = True
    db.commit()
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user or not user.is_active:
        raise UnauthorizedError("User not found")
    return _issue_tokens(db, user)


def logout_user(db: Session, refresh_token_str: str) -> None:
    token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token_str).first()
    if token:
        token.revoked = True
        db.commit()


def _issue_tokens(db: Session, user: User) -> dict:
    access = create_access_token({"sub": str(user.id)})
    refresh = create_refresh_token({"sub": str(user.id)})
    expires = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db.add(RefreshToken(user_id=user.id, token=refresh, expires_at=expires))
    db.commit()
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}


def get_or_create_google_user(db: Session, google_id: str, email: str, full_name: str | None, avatar_url: str | None) -> User:
    user = db.query(User).filter(User.google_id == google_id).first()
    if not user:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.google_id = google_id
            user.avatar_url = avatar_url
        else:
            user = User(email=email, full_name=full_name, google_id=google_id, avatar_url=avatar_url, is_verified=True, oauth_provider="google")
            db.add(user)
    db.commit()
    db.refresh(user)
    return user
