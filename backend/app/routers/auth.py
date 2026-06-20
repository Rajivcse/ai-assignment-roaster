import logging
import secrets
import time
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.auth import RegisterRequest, LoginResponse, RefreshRequest, UserResponse, UpdateProfileRequest
from app.services.auth_service import register_user, login_user, refresh_tokens, logout_user, get_or_create_google_user
from app.auth.google_oauth import get_google_auth_url, exchange_code_for_tokens, get_google_user_info
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])

# Maps state token → expiry timestamp (unix seconds). Entries expire after 10 minutes.
# NOTE: This is in-process storage and will not survive worker restarts or scale beyond
# a single process. For multi-worker deployments, migrate to Redis or a DB-backed store.
_OAUTH_STATE_TTL = 600  # 10 minutes
_oauth_states: dict[str, float] = {}


def _purge_expired_states() -> None:
    """Remove stale OAuth state entries to prevent unbounded memory growth."""
    now = time.time()
    expired = [k for k, exp in _oauth_states.items() if exp < now]
    for k in expired:
        del _oauth_states[k]


@router.post("/register", status_code=201, response_model=UserResponse)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, req.email, req.password, req.full_name)
    return user


@router.post("/login", response_model=LoginResponse)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return login_user(db, form.username, form.password)


@router.post("/refresh", response_model=LoginResponse)
async def refresh(req: RefreshRequest, db: Session = Depends(get_db)):
    return refresh_tokens(db, req.refresh_token)


@router.post("/logout")
async def logout(req: RefreshRequest, db: Session = Depends(get_db)):
    logout_user(db, req.refresh_token)
    return {"message": "Logged out"}


@router.get("/me", response_model=UserResponse)
async def me(current_user=Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_me(req: UpdateProfileRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    if req.full_name is not None:
        current_user.full_name = req.full_name
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/google")
async def google_login():
    _purge_expired_states()
    state = secrets.token_urlsafe(32)
    _oauth_states[state] = time.time() + _OAUTH_STATE_TTL
    return RedirectResponse(get_google_auth_url(state))


@router.get("/google/callback")
async def google_callback(code: str, state: str | None = None, db: Session = Depends(get_db)):
    # CSRF protection: state parameter is REQUIRED — reject requests that omit it.
    if not state:
        raise HTTPException(400, "Missing OAuth state parameter")
    _purge_expired_states()
    expiry = _oauth_states.get(state)
    if expiry is None or expiry < time.time():
        # Remove if present but expired
        _oauth_states.pop(state, None)
        raise HTTPException(400, "Invalid or expired OAuth state")
    del _oauth_states[state]

    tokens = await exchange_code_for_tokens(code)
    user_info = await get_google_user_info(tokens["access_token"])
    user = get_or_create_google_user(
        db,
        google_id=user_info["id"],
        email=user_info["email"],
        full_name=user_info.get("name"),
        avatar_url=user_info.get("picture"),
    )
    from app.services.auth_service import _issue_tokens
    token_data = _issue_tokens(db, user)
    # Tokens are passed via a fragment (hash) so they never reach the server in Referer
    # headers. The frontend reads window.location.hash and immediately replaces the URL.
    redirect_url = (
        f"{settings.FRONTEND_URL}/auth/callback"
        f"#access_token={token_data['access_token']}"
        f"&refresh_token={token_data['refresh_token']}"
    )
    return RedirectResponse(redirect_url)
