from __future__ import annotations

from models.opportunity import Opportunity
from datetime import datetime
from urllib.parse import urlparse, urlunparse
import re


def _clean_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def _normalize_host(host: str) -> str:
    if not host:
        return host
    # Conservative normalization: title-case host names (not all-caps)
    h = _clean_whitespace(host)
    return h.title()


def _normalize_url(url: str) -> str | None:
    if not url:
        return None
    url = url.strip()
    try:
        p = urlparse(url)
        # Normalize path: collapse multiple slashes
        path = re.sub(r"/{2,}", "/", p.path or "/")
        # Remove trailing slash for non-root paths
        if path.endswith("/") and len(path) > 1:
            path = path.rstrip("/")

        new = p._replace(path=path)
        return urlunparse(new)
    except Exception:
        return url


def normalize_opportunity(op: Opportunity | dict) -> dict:
    """Convert an Opportunity into a normalized dict.

    Only safe deterministic normalizations are applied.
    """
    # Support both Opportunity objects and plain dicts
    payload = None
    if isinstance(op, Opportunity):
        payload = op.to_dict()
    elif isinstance(op, dict):
        payload = op
    else:
        # Fallback: coerce to string fields where possible
        payload = {"title": str(op)}

    n = {}
    n["title"] = _clean_whitespace(payload.get("title", ""))
    n["host"] = _normalize_host(payload.get("host", ""))
    n["url"] = _normalize_url(payload.get("url"))
    n["description"] = _clean_whitespace(payload.get("description", ""))
    n["tags"] = [t.strip() for t in (payload.get("tags") or []) if t and t.strip()]
    n["deadline"] = payload.get("deadline")
    n["source"] = payload.get("source")
    n["_raw"] = payload
    return n
