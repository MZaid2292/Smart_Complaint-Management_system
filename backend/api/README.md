# CivicConnect AI — REST API (FastAPI)

The REST API layer of the CivicConnect AI cloud architecture (see the root
`CLAUDE.md`). It verifies the Supabase access token sent by the Flutter app and
reads the **existing** Supabase Postgres database. It never creates, alters or
migrates tables.

Phase 1 endpoints:

| Method | Path | Auth | Returns |
|---|---|---|---|
| GET | `/health` | none | `{"status": "ok", "database": "ok"}` (503 if the DB is unreachable) |
| GET | `/me` | Bearer token | `{"id", "email", "role"}` |

## Structure (MVC)

```
app/
  main.py          FastAPI app, CORS, routers
  core/            config (.env), database session, JWT security + roles
  models/          SQLAlchemy models of existing tables
  schemas/         Pydantic response models
  controllers/     APIRouters (HTTP only)
  services/        business logic (role lookup for now)
tests/             pytest, no real Supabase needed
```

## Run locally (Windows, PowerShell)

```powershell
cd backend\api
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install -r requirements.txt
Copy-Item .env.example .env           # then edit .env with your values
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> for the interactive Swagger UI
(<http://127.0.0.1:8000/health> for a quick check).

To call `/me` from the docs page: click **Authorize** and paste a Supabase
access token (the `access_token` of a signed-in user — in the Flutter app it is
`Supabase.instance.client.auth.currentSession.accessToken`).

## Tests

```powershell
python -m pytest
```

The tests use an in-memory SQLite copy of the `profiles` table and tokens
signed inside the tests (an HS256 test secret, and a generated ES256 key that
stands in for the project's JWKS), so no internet or database is needed.

## Authentication

* The Flutter app sends `Authorization: Bearer <supabase access token>`.
* Tokens signed with Supabase's **asymmetric keys (ES256/RS256)** are verified
  with the public keys from `{SUPABASE_URL}/auth/v1/.well-known/jwks.json`
  (cached for `JWKS_CACHE_SECONDS`, default 600). This project publishes an
  ES256 key, so this is the normal path and no secret is required.
* Tokens signed with the **legacy HS256 secret** are verified with
  `SUPABASE_JWT_SECRET`, only if it is set.
* Every token must have a valid signature, an unexpired `exp`, a `sub`, the
  audience `authenticated`, and (when `SUPABASE_URL` is set) the issuer
  `{SUPABASE_URL}/auth/v1`. Unsigned (`alg: none`) tokens are rejected.
* `require_role("municipal_admin")` (and `citizen`, `contractor`, `inspector`,
  `finance`) reads `public.profiles.role` for the token's `sub` — the same
  rule as the database function `private.has_role()`.
* Missing/invalid/expired token → **401**; valid token but wrong role (or no
  profile) → **403**.

## Database connection

`DATABASE_URL` must point to the existing Supabase Postgres (session pooler,
`postgresql+psycopg://…`). In this phase the API only reads the caller's own
`profiles` row, looked up by the verified token's `sub`. Later phases that
write data will apply the caller's identity per request (`set local role
authenticated` + JWT claims) so the existing RLS policies and workflow
functions keep enforcing permissions; the service_role key is never used for
user actions.
