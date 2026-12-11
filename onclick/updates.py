"""Update check: compare this build's stamp with the newest published release.

CI writes onclick/_build.py (BUILD_TIME, ISO UTC) before packaging. If the stamp is missing (running from
source) or the release API is unreachable (e.g. the repo is private and no token), the check quietly
reports "no update" -- it must never get in the user's way.
"""
from __future__ import annotations

import requests

REPO = "Rahulrachu/onclick-ai"
API = f"https://api.github.com/repos/{REPO}/releases/tags/latest"
DOWNLOAD = f"https://github.com/{REPO}/releases/download/latest/OnClickAI.exe"


def build_time() -> str:
    try:
        from . import _build  # written by CI
        return str(_build.BUILD_TIME)
    except Exception:
        return ""


def check(timeout: float = 5.0, current: str | None = None) -> dict:
    """Return {available: bool, url, published, current, error?}."""
    cur = build_time() if current is None else current
    out = {"available": False, "url": DOWNLOAD, "published": "", "current": cur}
    if not cur:
        return out
    try:
        r = requests.get(API, timeout=timeout, headers={"Accept": "application/vnd.github+json"})
        if r.status_code != 200:
            out["error"] = f"HTTP {r.status_code}"
            return out
        data = r.json()
        # The "latest" release is re-used by every build, so published_at never moves; asset upload time does.
        pub = max([a.get("updated_at") or "" for a in data.get("assets", [])] or [""]) or data.get("published_at") or ""
        out["published"] = pub
        # The release is published right after the build finishes, so allow 30 min of slack before
        # calling our own build "old". ISO-8601 UTC strings compare lexicographically.
        out["available"] = bool(pub) and _shift(pub, -30) > cur
    except Exception as e:  # network down, bad JSON, ...
        out["error"] = str(e)[:100]
    return out


def _shift(iso: str, minutes: int) -> str:
    from datetime import datetime, timedelta, timezone
    d = datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    return (d + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S")
