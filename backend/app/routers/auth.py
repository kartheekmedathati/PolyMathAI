import hashlib
import secrets

from authlib.integrations.httpx_client import AsyncOAuth2Client
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserResponse
from app.services.auth_service import (
    create_access_token,
    create_refresh_token,
    upsert_user,
    verify_token,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class RegisterRequest(BaseModel):
    username: str
    password: str
    email: str | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/register")
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user with username and password."""
    email = data.email or f"{data.username}@polymathai.local"

    # Check if username/email already exists
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User already exists")

    result = await db.execute(
        select(User).where(User.display_name == data.username)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        email=email,
        display_name=data.username,
        password_hash=_hash_password(data.password),
        oauth_provider="local",
        oauth_id=f"local-{data.username}",
        role=UserRole.APPROVED,
    )
    db.add(user)
    await db.flush()

    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "display_name": user.display_name,
            "role": user.role,
        },
    }


@router.post("/login")
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """Login with username and password."""
    # Find by display_name (username)
    result = await db.execute(
        select(User).where(User.display_name == data.username)
    )
    user = result.scalar_one_or_none()

    if user is None or user.password_hash is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    if user.password_hash != _hash_password(data.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "display_name": user.display_name,
            "role": user.role,
        },
    }

OAUTH_CONFIGS = {
    "google": {
        "authorize_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
        "scopes": "openid email profile",
    },
    "github": {
        "authorize_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "userinfo_url": "https://api.github.com/user",
        "scopes": "user:email",
    },
}

# In-memory state store (use Redis in production)
_oauth_states: dict[str, str] = {}


@router.get("/login/{provider}")
async def oauth_login(provider: str):
    if provider not in OAUTH_CONFIGS:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")

    config = OAUTH_CONFIGS[provider]
    client_id = getattr(settings, f"{provider}_client_id")
    client_secret = getattr(settings, f"{provider}_client_secret")

    if not client_id or not client_secret:
        raise HTTPException(status_code=400, detail=f"{provider} OAuth not configured")

    state = secrets.token_urlsafe(32)
    redirect_uri = f"{settings.api_url}/api/auth/callback/{provider}"

    client = AsyncOAuth2Client(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
    )

    uri, _ = client.create_authorization_url(
        config["authorize_url"],
        state=state,
        scope=config["scopes"],
    )

    _oauth_states[state] = provider
    return {"authorization_url": uri}


@router.get("/callback/{provider}")
async def oauth_callback(
    provider: str,
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
):
    if provider not in OAUTH_CONFIGS:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")

    stored_provider = _oauth_states.pop(state, None)
    if stored_provider != provider:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    config = OAUTH_CONFIGS[provider]
    client_id = getattr(settings, f"{provider}_client_id")
    client_secret = getattr(settings, f"{provider}_client_secret")
    redirect_uri = f"{settings.api_url}/api/auth/callback/{provider}"

    client = AsyncOAuth2Client(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
    )

    token = await client.fetch_token(
        config["token_url"],
        code=code,
        grant_type="authorization_code",
    )

    # Fetch user info
    resp = await client.get(config["userinfo_url"])
    user_info = resp.json()

    if provider == "google":
        email = user_info["email"]
        display_name = user_info.get("name", email)
        avatar_url = user_info.get("picture")
        oauth_id = user_info["id"]
    elif provider == "github":
        email = user_info.get("email", "")
        if not email:
            # Fetch email from GitHub emails endpoint
            email_resp = await client.get("https://api.github.com/user/emails")
            emails = email_resp.json()
            primary = next((e for e in emails if e.get("primary")), emails[0])
            email = primary["email"]
        display_name = user_info.get("name") or user_info["login"]
        avatar_url = user_info.get("avatar_url")
        oauth_id = str(user_info["id"])
    else:
        raise HTTPException(status_code=400)

    user = await upsert_user(
        db,
        oauth_provider=provider,
        oauth_id=oauth_id,
        email=email,
        display_name=display_name,
        avatar_url=avatar_url,
    )

    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)

    # Redirect to frontend with tokens
    redirect_url = (
        f"{settings.app_url}/oauth/callback"
        f"?access_token={access_token}"
        f"&refresh_token={refresh_token}"
    )
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=redirect_url)


@router.post("/dev-login")
async def dev_login(
    email: str = "admin@polymathai.org",
    display_name: str = "Dev User",
    role: str = "admin",
    db: AsyncSession = Depends(get_db),
):
    """Dev-only login endpoint. Creates or finds a user and returns tokens."""
    from app.models.user import UserRole

    user = await upsert_user(
        db,
        oauth_provider="dev",
        oauth_id=f"dev-{email}",
        email=email,
        display_name=display_name,
    )

    # Set the requested role directly
    role_enum = UserRole(role)
    user.role = role_enum
    await db.flush()

    access_token = create_access_token(user.id, user.role)
    refresh_token_val = create_refresh_token(user.id)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token_val,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "display_name": user.display_name,
            "role": user.role,
        },
    }


@router.post("/refresh")
async def refresh_token(
    refresh_token: str,
    db: AsyncSession = Depends(get_db),
):
    payload = verify_token(refresh_token, token_type="refresh")
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    from sqlalchemy import select
    import uuid
    from app.models.user import User

    result = await db.execute(
        select(User).where(User.id == uuid.UUID(payload["sub"]))
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    new_access_token = create_access_token(user.id, user.role)
    new_refresh_token = create_refresh_token(user.id)

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
    }
