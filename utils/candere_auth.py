"""
Inject Candere auth (cookies from auth.json) into a browser context when URL becomes Candere.
Kalyan site loads in a clean context; auth is loaded only after navigating to Candere
(e.g. via Shop Online) so Kalyan does not redirect.
"""

import json
import os
from typing import Any, List

# Project root: one level up from utils/
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _auth_state_path() -> str:
    explicit = os.environ.get("KALYAN_AUTH_STATE", "").strip()
    if explicit:
        return explicit
    for name in ("auth.json", "auth_state.json"):
        path = os.path.join(_PROJECT_ROOT, name)
        if os.path.isfile(path):
            return path
    return os.path.join(_PROJECT_ROOT, "auth.json")


def _load_candere_cookies() -> List[Any]:
    """Read auth state file and return cookies whose domain contains candere."""
    path = _auth_state_path()
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        cookies = data.get("cookies") or []
        return [c for c in cookies if "candere" in (c.get("domain") or "").lower()]
    except Exception:
        return []


def inject_candere_auth(context: Any) -> None:
    """
    Add Candere-domain cookies from auth.json into the given Playwright context.
    Call this when the browser has navigated to Candere (e.g. after Shop Online click
    or after page.goto(candere_url)) so Candere tab is logged in.
    """
    cookies = _load_candere_cookies()
    if cookies:
        context.add_cookies(cookies)
