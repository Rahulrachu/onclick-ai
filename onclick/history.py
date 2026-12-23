"""Saved chats: one small JSON file per chat in %APPDATA%/OnClickAI/history."""
from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

from .config import app_dir

MAX_CHATS = 200


def _dir() -> Path:
    d = app_dir() / "history"
    d.mkdir(parents=True, exist_ok=True)
    return d


def new_id() -> str:
    return time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]


def add_turn(chat_id: str, prompt: str, answer: str) -> None:
    """Append one (prompt, answer) pair; the first prompt becomes the title."""
    p = _dir() / f"{chat_id}.json"
    data = {"id": chat_id, "title": prompt[:60], "updated": time.time(), "turns": []}
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    data["turns"].append({"prompt": prompt, "answer": answer})
    data["updated"] = time.time()
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for old in sorted(_dir().glob("*.json"), key=lambda f: f.stat().st_mtime)[:-MAX_CHATS]:
        old.unlink(missing_ok=True)


def list_chats(query: str = "") -> list[dict]:
    """Newest first; a non-empty query keeps chats whose title, prompts or answers contain it."""
    out = []
    q = (query or "").strip().lower()
    for f in _dir().glob("*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            if q:
                hay = (d.get("title", "") + " " + " ".join(
                    t.get("prompt", "") + " " + t.get("answer", "") for t in d.get("turns", []))).lower()
                if q not in hay:
                    continue
            out.append({"id": d["id"], "title": d.get("title", ""), "updated": d.get("updated", 0), "turns": len(d.get("turns", []))})
        except (OSError, ValueError, KeyError):
            continue
    return sorted(out, key=lambda d: d["updated"], reverse=True)


def load(chat_id: str) -> dict | None:
    p = _dir() / f"{Path(chat_id).name}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def rename(chat_id: str, title: str) -> bool:
    """Give a saved chat a new title (trimmed, max 80 chars). False if missing or blank."""
    title = " ".join((title or "").split())[:80]
    d = load(chat_id)
    if not d or not title:
        return False
    d["title"] = title
    (_dir() / f"{Path(chat_id).name}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return True


def delete(chat_id: str) -> None:
    (_dir() / f"{Path(chat_id).name}.json").unlink(missing_ok=True)


MAX_CONTEXT_TURNS = 12
MAX_ANSWER_CHARS = 2000


def as_messages(turns: list[dict]) -> list[dict]:
    """Prior turns as plain chat messages so a reopened chat keeps its context.

    Only the latest MAX_CONTEXT_TURNS turns are kept and very long answers are
    shortened, so continuing a long chat does not blow the model's context.
    """
    msgs = []
    for t in turns[-MAX_CONTEXT_TURNS:]:
        msgs.append({"role": "user", "content": t["prompt"]})
        if t.get("answer"):
            a = t["answer"]
            if len(a) > MAX_ANSWER_CHARS:
                a = a[:MAX_ANSWER_CHARS] + " …[shortened]"
            msgs.append({"role": "assistant", "content": a})
    return msgs


def answer_for_event(kind: str, data: dict) -> str | None:
    """The text to save for a finished or failed run, or None for events that save nothing.

    Failed runs are saved too, so a prompt that hit a model error is not lost and can be
    reopened and continued from the history list.
    """
    text = (data or {}).get("text") or ""
    if kind == "error":
        return f"(Stopped by an error: {text})" if text else "(Stopped by an error.)"
    if kind == "done":
        return text or None
    return None


def export_markdown(chat_id: str) -> str | None:
    """A saved chat as a Markdown document, or None if it does not exist."""
    d = load(chat_id)
    if not d:
        return None
    out = [f"# {d.get('title') or 'OnClick AI chat'}", ""]
    for t in d.get("turns", []):
        out += ["## You", "", t.get("prompt", ""), "", "## OnClick AI", "", t.get("answer") or "(no answer)", ""]
    return "\n".join(out)
