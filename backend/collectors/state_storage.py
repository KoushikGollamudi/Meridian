"""Simple JSON-backed state storage for collectors.

Provides read/write/delete helpers and ensures directory creation and
atomic writes using temporary files and os.replace().
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


# Default state directory (can be overridden in tests)
STATE_DIR = Path(__file__).parent.parent / "data" / "state"



def _ensure_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def read_json(filename: str) -> Any:
    base = Path(STATE_DIR)
    target = base / filename
    if not target.exists():
        return None
    try:
        with target.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        # Corrupted JSON — rename the file for debugging and return None
        corrupt = target.with_suffix(target.suffix + ".corrupt")
        try:
            os.replace(str(target), str(corrupt))
        except Exception:
            pass
        return None


def write_json(filename: str, data: Any) -> None:
    base = Path(STATE_DIR)
    target = base / filename
    _ensure_dir(target)
    tmp = target.with_suffix(".tmp")
    # Write atomically to a temp file then replace
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(str(tmp), str(target))


def delete(filename: str) -> None:
    base = Path(STATE_DIR)
    target = base / filename
    try:
        if target.exists():
            target.unlink()
    except Exception:
        pass


__all__ = ["STATE_DIR", "read_json", "write_json", "delete"]
