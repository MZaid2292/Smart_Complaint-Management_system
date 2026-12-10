"""Supabase JWT verification and role checks.

Supabase can sign access tokens two ways; both are supported:

* Asymmetric signing keys (ES256 / RS256) — verified with the project's public
  keys from {SUPABASE_URL}/auth/v1/.well-known/jwks.json (cached). This
  project publishes an ES256 key, so this is the normal path.
* Legacy shared secret (HS256) — verified with SUPABASE_JWT_SECRET, only if it
  is configured.

Every token must carry a valid signature, an unexpired `exp`, a `sub`, and the
audience "authenticated"; when SUPABASE_URL is set the issuer must be
{SUPABASE_URL}/auth/v1. Unsigned ("none") and unknown algorithms are rejected.
"""

import uuid
from collections.abc import Callable
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.services.profile_service import ROLES, get_role

ASYMMETRIC_ALGORITHMS = frozenset({"ES256", "RS256", "EdDSA"})

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    id: uuid.UUID
    email: str | None = None


class AuthorizedUser(CurrentUser):
    role: str


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


@lru_cache
def get_jwks_client() -> jwt.PyJWKClient | None:
    """Cached JWKS client (public keys are cached for jwks_cache_seconds)."""
    settings = get_settings()
    if not settings.jwks_url:
        return None
    return jwt.PyJWKClient(
        settings.jwks_url, cache_keys=True, lifespan=settings.jwks_cache_seconds
    )


def decode_token(
    token: str,
    settings: Settings,
    jwks_client: jwt.PyJWKClient | None,
) -> dict:
    """Verify signature, expiry, audience (and issuer) and return the claims."""
    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise _unauthorized("Malformed token") from exc

    alg = header.get("alg")
    if alg in ASYMMETRIC_ALGORITHMS:
        if jwks_client is None:
            raise _unauthorized("Token verification is not configured")
        try:
            key = jwks_client.get_signing_key_from_jwt(token).key
        except jwt.PyJWTError as exc:
            raise _unauthorized("Unknown signing key") from exc
    elif alg == "HS256":
        if not settings.supabase_jwt_secret:
            raise _unauthorized("Token verification is not configured")
        key = settings.supabase_jwt_secret
    else:
        # Includes "none": never accept unsigned or unexpected algorithms.
        raise _unauthorized("Unsupported token algorithm")

    try:
        return jwt.decode(
            token,
            key,
            algorithms=[alg],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options={"require": ["exp", "sub", "aud"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise _unauthorized("Token expired") from exc
    except jwt.PyJWTError as exc:
        raise _unauthorized("Invalid token") from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
    jwks_client: jwt.PyJWKClient | None = Depends(get_jwks_client),
) -> CurrentUser:
    """Dependency: the authenticated user from `Authorization: Bearer <token>`."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized("Missing bearer token")
    claims = decode_token(credentials.credentials, settings, jwks_client)
    try:
        user_id = uuid.UUID(str(claims["sub"]))
    except ValueError as exc:
        raise _unauthorized("Invalid subject") from exc
    return CurrentUser(id=user_id, email=claims.get("email"))


def require_role(*allowed: str) -> Callable[..., AuthorizedUser]:
    """Dependency factory: allow only users whose trusted profiles.role is one
    of `allowed` (same rule as private.has_role). 401 without a valid token,
    403 for any other role or a missing profile."""
    unknown = set(allowed) - ROLES
    if not allowed or unknown:
        raise ValueError(f"Unknown role(s): {sorted(unknown) or 'none given'}")

    def dependency(
        user: CurrentUser = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> AuthorizedUser:
        role = get_role(db, user.id)
        if role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role",
            )
        return AuthorizedUser(id=user.id, email=user.email, role=role)

    return dependency
