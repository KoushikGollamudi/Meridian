"""In-memory cursor store for incremental collection.

This module provides a simple, deterministic in-memory cursor store that
records the last processed stable identifier for a source. It is intentionally
minimal and synchronous. All timestamps are timezone-aware UTC.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, Optional
from collectors.state_storage import read_json, write_json, delete
from datetime import datetime
from typing import Any


_LOADED = False
_CURSOR_FILENAME = "cursors.json"


@dataclass
class Cursor:
    source_id: str
    cursor_value: Optional[str] = None
    updated_at: Optional[datetime] = None


# In-memory map: normalized source_id -> Cursor
_CURSORS: Dict[str, Cursor] = {}


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def get(source_id: str) -> Optional[Cursor]:
    global _LOADED
    if not _LOADED:
        _load_cursors()
    return _CURSORS.get(str(source_id).strip().lower())


def set(source_id: str, cursor_value: str, updated_at: Optional[datetime] = None) -> None:
    key = str(source_id).strip().lower()
    ts = updated_at or _now_utc()
    if ts.tzinfo is None:
        raise ValueError("updated_at must be timezone-aware UTC")
    _CURSORS[key] = Cursor(source_id=key, cursor_value=str(cursor_value), updated_at=ts)
    _persist_cursors()


def clear(source_id: str) -> None:
    key = str(source_id).strip().lower()
    _CURSORS.pop(key, None)
    _persist_cursors()


def reset_cursors() -> None:
    _CURSORS.clear()
    try:
        delete(_CURSOR_FILENAME)
    except Exception:
        pass


def _serialize_cursor(c: Cursor) -> dict:
    return {"source_id": c.source_id, "cursor_value": c.cursor_value, "updated_at": c.updated_at.isoformat() if c.updated_at else None}


def _deserialize_cursor(d: Any) -> Cursor:
    ts = d.get("updated_at")
    updated_at = None
    if ts:
        try:
            updated_at = datetime.fromisoformat(ts)
            if updated_at.tzinfo is None:
                from datetime import timezone

                updated_at = updated_at.replace(tzinfo=timezone.utc)
            else:
                updated_at = updated_at.astimezone(updated_at.tzinfo)
        except Exception:
            updated_at = None
    return Cursor(source_id=d.get("source_id"), cursor_value=d.get("cursor_value"), updated_at=updated_at)


def _persist_cursors() -> None:
    payload = {k: _serialize_cursor(v) for k, v in _CURSORS.items()}
    try:
        write_json(_CURSOR_FILENAME, payload)
    except Exception:
        pass


def _load_cursors() -> None:
    global _LOADED
    try:
        data = read_json(_CURSOR_FILENAME)
        if not data:
            _LOADED = True
            return
        for k, v in data.items():
            try:
                _CURSORS[k] = _deserialize_cursor(v)
            except Exception:
                continue
    finally:
        _LOADED = True


__all__ = ["Cursor", "get", "set", "clear", "reset_cursors"]
