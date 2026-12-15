"""
memory.py — The ONLY module in KiranaGuard that talks to Geniffy (server-side).

Follows the PS-06 Geniffy integration contract:
  - One shared Geniffy client per process reading GENIFFY_API_KEY from env
  - Per-user isolated spaces: client.space(f"user_{user_id}")
  - Core functions: space_for, recall, remember, forget
  - Visibility & correction helpers: inspect_memory (uses context + list), correct_memory, wait_for_source
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv
from geniffy import Geniffy, GeniffyError

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("kiranaguard.memory")

_client: Optional[Geniffy] = None


def _get_client() -> Geniffy:
    """Return a single shared Geniffy client per process."""
    global _client
    if _client is None:
        api_key = os.getenv("GENIFFY_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "GENIFFY_API_KEY is not set. Add it to your .env file on the server."
            )
        _client = Geniffy(api_key=api_key)
    return _client


def is_configured() -> bool:
    """Return True if GENIFFY_API_KEY is present in the environment."""
    return bool(os.getenv("GENIFFY_API_KEY", "").strip())


def _log_geniffy_error(action: str, exc: GeniffyError) -> str:
    """Log Geniffy errors with X-Request-ID when available."""
    request_id = getattr(exc, "request_id", None) or getattr(exc, "x_request_id", None)
    logger.error(
        "Geniffy %s failed (X-Request-ID=%s): %s",
        action,
        request_id or "n/a",
        exc,
    )
    return f"Geniffy error during {action} (X-Request-ID: {request_id or 'n/a'}): {exc}"


def space_for(user_id: str) -> Geniffy:
    """Return the isolated Geniffy memory space for a signed-in shop/user."""
    clean_id = user_id.strip() or "default_shop"
    return _get_client().space(f"user_{clean_id}")


def recall(user_id: str, cue: str) -> str:
    """
    Recall pre-compiled memory briefing for a user/shop before the app acts.
    Returns 'Nothing is known about this user yet.' if empty.
    """
    try:
        result = space_for(user_id).briefing(cue=cue)
        return result.strip() if result and result.strip() else "Nothing is known about this user yet."
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("recall/briefing", exc)) from exc


def remember(user_id: str, user_message: str, title: Optional[str] = None) -> dict[str, Any]:
    """
    Save a user action, observation, or outcome to Geniffy.
    Only saves user-submitted facts/outcomes — never AI guesses.
    """
    try:
        source = space_for(user_id).memories.add(
            messages=[{"role": "user", "content": user_message}],
            title=title,
        )
        return {
            "source_id": getattr(source, "id", None),
            "status": getattr(source, "status", "queued"),
        }
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("remember/add", exc)) from exc


def inspect_memory(user_id: str, question: str = "What do you remember about customers, credit history, and suppliers?") -> dict[str, Any]:
    """
    Make memory visible for the 'What do you remember?' view using context() and memories.list().
    """
    try:
        mem = space_for(user_id)
        summary = mem.context(question)
        page = mem.memories.list(limit=30)
        items = []
        for m in getattr(page, "items", []) or getattr(page, "memories", []) or []:
            items.append(
                {
                    "id": getattr(m, "id", None),
                    "text": getattr(m, "text", None) or getattr(m, "content", str(m)),
                    "kind": getattr(m, "kind", None),
                }
            )
        return {
            "context": summary or "No memories stored yet for this shop.",
            "items": items,
        }
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("inspect_memory", exc)) from exc


def correct_memory(user_id: str, memory_id: int, new_text: str) -> dict[str, Any]:
    """Correct an inaccurate or outdated memory in place."""
    try:
        return space_for(user_id).memories.correct(memory_id=memory_id, text=new_text)
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("correct_memory", exc)) from exc


def delete_memory(user_id: str, memory_id: int) -> None:
    """Delete a single memory item by ID (e.g., after a credit log is settled)."""
    try:
        space_for(user_id).memories.delete(memory_id=memory_id)
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("delete_memory", exc)) from exc


def forget(user_id: str) -> None:
    """Erase all memories in the user's isolated space ('Forget me')."""
    try:
        clean_id = user_id.strip() or "default_shop"
        _get_client().forget_space(f"user_{clean_id}")
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("forget_space", exc)) from exc


def wait_for_source(user_id: str, source_id: str, timeout: float = 90.0) -> Any:
    """Wait until Geniffy finishes indexing a source (used in integration tests)."""
    try:
        return space_for(user_id).sources.wait(source_id=source_id, timeout=timeout)
    except GeniffyError as exc:
        raise RuntimeError(_log_geniffy_error("sources.wait", exc)) from exc
