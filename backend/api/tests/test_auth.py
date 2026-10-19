import time

import jwt
import pytest
from fastapi import APIRouter, Depends

from app.core.security import AuthorizedUser, require_role
from app.main import app
from tests.conftest import (
    ADMIN_ID,
    CITIZEN_ID,
    ISSUER,
    NO_PROFILE_ID,
    make_token,
)


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# A route that exists only in the tests, protected by require_role.
_admin_router = APIRouter()


@_admin_router.get("/_test/admin-only")
def admin_only(user: AuthorizedUser = Depends(require_role("municipal_admin"))):
    return {"id": str(user.id), "role": user.role}


app.include_router(_admin_router)


def test_health_returns_200(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_me_without_token_is_401(client):
    response = client.get("/me")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_garbage_token_is_401(client):
    assert client.get("/me", headers=auth("not-a-jwt")).status_code == 401


def test_me_with_wrong_secret_is_401(client):
    token = make_token(CITIZEN_ID, secret="some-other-secret-that-is-long-enough")
    assert client.get("/me", headers=auth(token)).status_code == 401


def test_me_with_expired_token_is_401(client):
    token = make_token(CITIZEN_ID, expires_in=-60)
    response = client.get("/me", headers=auth(token))
    assert response.status_code == 401
    assert response.json()["detail"] == "Token expired"


def test_me_with_wrong_audience_is_401(client):
    token = make_token(CITIZEN_ID, audience="anon")
    assert client.get("/me", headers=auth(token)).status_code == 401


def test_me_with_wrong_issuer_is_401(client):
    token = make_token(CITIZEN_ID, issuer="https://evil.example.com/auth/v1")
    assert client.get("/me", headers=auth(token)).status_code == 401


def test_unsigned_token_is_401(client):
    token = jwt.encode(
        {"sub": str(CITIZEN_ID), "aud": "authenticated",
         "exp": int(time.time()) + 60},
        key=None,
        algorithm="none",
    )
    assert client.get("/me", headers=auth(token)).status_code == 401


def test_me_with_valid_hs256_token_returns_role(client):
    token = make_token(CITIZEN_ID, email="sana@example.com")
    response = client.get("/me", headers=auth(token))
    assert response.status_code == 200
    assert response.json() == {
        "id": str(CITIZEN_ID),
        "email": "sana@example.com",
        "role": "citizen",
    }


def test_me_with_valid_es256_token_via_jwks(client, es256_key):
    """The project's real tokens are ES256, verified with the JWKS public key."""
    now = int(time.time())
    token = jwt.encode(
        {"sub": str(ADMIN_ID), "email": "officer@example.com",
         "aud": "authenticated", "iss": ISSUER, "exp": now + 3600},
        es256_key,
        algorithm="ES256",
        headers={"kid": "test-kid"},
    )
    response = client.get("/me", headers=auth(token))
    assert response.status_code == 200
    assert response.json()["role"] == "municipal_admin"


def test_me_without_profile_returns_null_role(client):
    response = client.get("/me", headers=auth(make_token(NO_PROFILE_ID)))
    assert response.status_code == 200
    assert response.json()["role"] is None


def test_require_role_rejects_citizen_with_403(client):
    response = client.get(
        "/_test/admin-only", headers=auth(make_token(CITIZEN_ID))
    )
    assert response.status_code == 403


def test_require_role_allows_municipal_admin(client):
    response = client.get("/_test/admin-only", headers=auth(make_token(ADMIN_ID)))
    assert response.status_code == 200
    assert response.json()["role"] == "municipal_admin"


def test_require_role_without_token_is_401(client):
    assert client.get("/_test/admin-only").status_code == 401


def test_require_role_rejects_unknown_role_names():
    with pytest.raises(ValueError):
        require_role("admin")
