"""
Supabase email/password auth.
Falls back to demo mode (any credentials accepted) when SUPABASE_URL is not set,
so the frontend works immediately during local development.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from config.settings import SUPABASE_URL, SUPABASE_KEY

_DEMO_MODE = not SUPABASE_URL or not SUPABASE_KEY


def is_demo_mode() -> bool:
    return _DEMO_MODE


def _client():
    from supabase import create_client
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def sign_in(email: str, password: str) -> dict:
    if _DEMO_MODE:
        return {"success": True, "user_id": "demo-user", "access_token": "demo-token"}
    try:
        resp = _client().auth.sign_in_with_password({"email": email, "password": password})
        return {
            "success": True,
            "user_id": resp.user.id,
            "access_token": resp.session.access_token,
        }
    except Exception as exc:
        return {"success": False, "error": str(exc)}


def sign_up(email: str, password: str, full_name: str = "", role: str = "fund_manager") -> dict:
    if _DEMO_MODE:
        return {"success": True, "message": "Demo mode — account created instantly."}
    try:
        resp = _client().auth.sign_up({
            "email": email,
            "password": password,
            "options": {"data": {"full_name": full_name, "role": role}},
        })
        return {"success": True, "message": "Account created! Check your email to confirm."}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


def sign_out(access_token: str = "") -> None:
    if _DEMO_MODE:
        return
    try:
        _client().auth.sign_out()
    except Exception:
        pass
