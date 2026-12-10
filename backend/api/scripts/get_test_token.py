"""Sign in a real Supabase user and call the local API's GET /me with the token.

Usage (from backend/api, with the API running on port 8000):

    .\\.venv\\Scripts\\python scripts\\get_test_token.py
    .\\.venv\\Scripts\\python scripts\\get_test_token.py --api http://127.0.0.1:8000

* Asks for email and password (the password is typed without echo).
* Signs in via Supabase Auth REST: POST /auth/v1/token?grant_type=password,
  using the anon key from the Flutter config (supabase.local.json).
* Calls GET /me on the local API with `Authorization: Bearer <access token>`.
* Prints ONLY the /me response. The password, the anon key and the access
  token are never printed or written anywhere.

Standard library only — no extra packages needed.
"""

import argparse
import getpass
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
FLUTTER_CONFIG = REPO_ROOT / "supabase.local.json"


def load_supabase_config() -> tuple[str, str]:
    try:
        cfg = json.loads(FLUTTER_CONFIG.read_text(encoding="utf-8"))
        return cfg["SUPABASE_URL"].rstrip("/"), cfg["SUPABASE_ANON_KEY"]
    except (OSError, KeyError, ValueError):
        sys.exit(f"Could not read SUPABASE_URL / SUPABASE_ANON_KEY from {FLUTTER_CONFIG}")


def request_json(req: urllib.request.Request) -> tuple[int, dict]:
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        try:
            return err.code, json.loads(err.read() or b"{}")
        except ValueError:
            return err.code, {}
    except urllib.error.URLError as err:
        sys.exit(f"Connection failed: {err.reason}")


def sign_in(supabase_url: str, anon_key: str, email: str, password: str) -> str:
    req = urllib.request.Request(
        f"{supabase_url}/auth/v1/token?grant_type=password",
        data=json.dumps({"email": email, "password": password}).encode(),
        headers={"apikey": anon_key, "Content-Type": "application/json"},
        method="POST",
    )
    status, body = request_json(req)
    if status != 200 or "access_token" not in body:
        # Supabase error text only (e.g. "Invalid login credentials") — never
        # echo the request.
        reason = body.get("error_description") or body.get("msg") or body.get(
            "error"
        ) or "unknown error"
        sys.exit(f"Sign-in failed ({status}): {reason}")
    return body["access_token"]


def call_me(api_base: str, token: str) -> tuple[int, dict]:
    req = urllib.request.Request(
        f"{api_base.rstrip('/')}/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    return request_json(req)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--api", default="http://127.0.0.1:8000", help="local API base URL"
    )
    args = parser.parse_args()

    supabase_url, anon_key = load_supabase_config()
    email = input("Email: ").strip()
    password = getpass.getpass("Password (hidden): ")

    token = sign_in(supabase_url, anon_key, email, password)
    del password
    status, body = call_me(args.api, token)
    del token

    print(f"GET /me -> {status}")
    print(json.dumps(body, indent=2))


if __name__ == "__main__":
    main()
