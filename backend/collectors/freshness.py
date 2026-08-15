"""Deterministic freshness decision layer for source collection.

This module provides a simple in-memory collection state registry and logic
to determine whether a registered source is due for collection based on its
`update_tier`.

Timezones: all datetimes are timezone-aware UTC.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

from source_registry import ALLOWED_UPDATE_TIERS
from collectors.state_storage import read_json, write_json, delete, STATE_DIR
from pathlib import Path
import json

# Centralized collection intervals (in minutes)
INTERVALS_MINUTES = {
    "instant": 0,
    "frequent": 120,
    "deep": 1440,
}


@dataclass
class CollectionState:
    source_id: str
    last_collected_at: Optional[datetime] = None
    status: str = "never_collected"  # 'never_collected' | 'success' | 'failed'


# In-memory state store: source_id -> CollectionState
_STATES: Dict[str, CollectionState] = {}
_LOADED = False
_STATE_FILENAME = "collection_state.json"


def _serialize_state(state: CollectionState) -> dict:
    return {
        "source_id": state.source_id,
        "last_collected_at": state.last_collected_at.isoformat() if state.last_collected_at else None,
        "status": state.status,
    }


def _deserialize_state(data: dict) -> CollectionState:
    ts = data.get("last_collected_at")
    last_collected_at = None
    if ts:
        try:
            last_collected_at = datetime.fromisoformat(ts)
            if last_collected_at.tzinfo is None:
                last_collected_at = last_collected_at.replace(tzinfo=timezone.utc)
            else:
                last_collected_at = last_collected_at.astimezone(timezone.utc)
        except Exception:
            last_collected_at = None
    return CollectionState(source_id=data.get("source_id"), last_collected_at=last_collected_at, status=data.get("status", "never_collected"))


def _persist_states() -> None:
    payload = {k: _serialize_state(v) for k, v in _STATES.items()}
    try:
        write_json(_STATE_FILENAME, payload)
    except Exception:
        pass


def _load_states() -> None:
    global _LOADED
    try:
        data = read_json(_STATE_FILENAME)
        if not data:
            _LOADED = True
            return
        for k, v in data.items():
            try:
                state = _deserialize_state(v)
                _STATES[k] = state
            except Exception:
                continue
    finally:
        _LOADED = True


def _ensure_tz_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        raise ValueError("Datetime must be timezone-aware (UTC)")
    return dt.astimezone(timezone.utc)


def get_state(source_id: str) -> Optional[CollectionState]:
    if not _LOADED:
        _load_states()
    return _STATES.get(str(source_id).strip().lower())


def record_success(source_id: str, timestamp: datetime) -> None:
    ts = _ensure_tz_aware(timestamp)
    key = str(source_id).strip().lower()
    state = _STATES.get(key) or CollectionState(source_id=key)
    state.last_collected_at = ts
    state.status = "success"
    _STATES[key] = state
    _persist_states()


def record_failure(source_id: str, timestamp: datetime) -> None:
    ts = _ensure_tz_aware(timestamp)
    key = str(source_id).strip().lower()
    state = _STATES.get(key) or CollectionState(source_id=key)
    # Do not update last_collected_at on failure; only record status/last failed time
    state.status = "failed"
    _STATES[key] = state
    _persist_states()


def is_due(source_def, current_time: Optional[datetime] = None) -> bool:
    """Return True if the source should be collected now.

    - `source_def` must have attributes: `identifier`, `update_tier`, and `enabled`.
    - `current_time` must be timezone-aware UTC if provided; otherwise now(UTC) is used.
    """
    if not getattr(source_def, "enabled", True):
        return False

    tier = getattr(source_def, "update_tier", None)
    if tier is None:
        raise ValueError("SourceDefinition missing 'update_tier'")

    tier = str(tier).strip()
    if tier not in INTERVALS_MINUTES:
        raise ValueError(f"Unsupported update_tier '{tier}'")

    if current_time is None:
        now = datetime.now(timezone.utc)
    else:
        now = _ensure_tz_aware(current_time)

    # instant sources are always due
    if tier == "instant":
        return True

    key = str(getattr(source_def, "identifier", "")).strip().lower()
    state = _STATES.get(key)

    # never collected => due
    if not state or state.status == "never_collected":
        return True

    # if last_collected_at is missing, treat as due
    if not state.last_collected_at:
        return True

    interval_minutes = INTERVALS_MINUTES[tier]
    elapsed = now - state.last_collected_at
    return elapsed >= timedelta(minutes=interval_minutes)


def reset_states() -> None:
    """Clear all in-memory collection states and persisted state file. Useful for tests."""
    _STATES.clear()
    try:
        delete(_STATE_FILENAME)
    except Exception:
        pass


__all__ = [
    "CollectionState",
    "record_success",
    "record_failure",
    "is_due",
    "get_state",
    "reset_states",
    "INTERVALS_MINUTES",
]
