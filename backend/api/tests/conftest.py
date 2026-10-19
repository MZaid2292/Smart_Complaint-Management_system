"""Test fixtures: no real Supabase or Postgres is used.

* Database: in-memory SQLite holding only the tables the tests read
  (created here for tests only — the app never creates tables).
* Tokens: signed in the tests with a test HS256 secret, or with a generated
  ES256 key that stands in for the project's JWKS.
"""

import time
import uuid
from types import SimpleNamespace

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.security import get_jwks_client
from app.main import app
from app.models import Municipality, Profile

TEST_SECRET = "test-secret-at-least-32-characters-long!!"
SUPABASE_URL = "https://test-project.supabase.co"
ISSUER = f"{SUPABASE_URL}/auth/v1"

CITIZEN_ID = uuid.UUID("11111111-1111-4111-8111-111111111111")
ADMIN_ID = uuid.UUID("22222222-2222-4222-8222-222222222222")
NO_PROFILE_ID = uuid.UUID("33333333-3333-4333-8333-333333333333")


def make_token(
    sub: uuid.UUID,
    *,
    email: str = "user@example.com",
    secret: str = TEST_SECRET,
    audience: str = "authenticated",
    expires_in: int = 3600,
    issuer: str = ISSUER,
) -> str:
    now = int(time.time())
    return jwt.encode(
        {
            "sub": str(sub),
            "email": email,
            "aud": audience,
            "role": "authenticated",
            "iss": issuer,
            "iat": now,
            "exp": now + expires_in,
        },
        secret,
        algorithm="HS256",
    )


@pytest.fixture
def es256_key():
    """A generated ES256 key pair standing in for the Supabase JWKS."""
    return ec.generate_private_key(ec.SECP256R1())


@pytest.fixture
def client(es256_key):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Municipality.__table__.create(engine)
    Profile.__table__.create(engine)
    TestSession = sessionmaker(bind=engine)
    with TestSession() as s:
        s.add_all(
            [
                Profile(id=CITIZEN_ID, display_name="Sana", role="citizen"),
                Profile(id=ADMIN_ID, display_name="Officer", role="municipal_admin"),
            ]
        )
        s.commit()

    def override_db():
        with TestSession() as s:
            yield s

    fake_jwks = SimpleNamespace(
        get_signing_key_from_jwt=lambda token: SimpleNamespace(
            key=es256_key.public_key()
        )
    )
    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_settings] = lambda: Settings(
        supabase_url=SUPABASE_URL, supabase_jwt_secret=TEST_SECRET
    )
    app.dependency_overrides[get_jwks_client] = lambda: fake_jwks
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()
