from __future__ import annotations

from typing import Any

from models.opportunity import Opportunity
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


def _normalized_string(value: Any, field_name: str, *, required: bool = False) -> str | None:
    """Normalize a text value while rejecting invalid required fields."""
    if value is None:
        if required:
            raise ValueError(f"Opportunity {field_name} is required")
        return None
    if not isinstance(value, str):
        raise ValueError(f"Opportunity {field_name} must be a string")
    value = _clean_whitespace(value)
    if required and not value:
        raise ValueError(f"Opportunity {field_name} is required")
    return value


def normalize_opportunity(op: Opportunity | dict) -> dict:
    """Convert an Opportunity into a normalized dict.

    Only safe deterministic normalizations are applied.
    """
    # Accept the canonical model, mappings, and model-like objects that expose
    # ``to_dict``. Arbitrary objects are not opportunity records.
    if isinstance(op, Opportunity):
        payload = op.to_dict()
    elif isinstance(op, dict):
        payload = dict(op)
    elif hasattr(op, "to_dict"):
        payload = op.to_dict()
    else:
        raise TypeError("Opportunity must be an Opportunity, mapping, or expose to_dict()")

    if not isinstance(payload, dict):
        # Some existing collection adapters expose only a stable URL. Retain
        # that narrow compatibility path; arbitrary objects without a usable
        # URL still fail validation rather than becoming fabricated records.
        url_attribute = getattr(op, "url", None)
        if isinstance(url_attribute, str) and url_attribute.strip():
            payload = {"title": url_attribute, "url": url_attribute}
        else:
            raise TypeError("Opportunity to_dict() must return a dictionary")

    title = _normalized_string(payload.get("title"), "title", required=True)
    host = _normalized_string(payload.get("host"), "host")
    description = _normalized_string(payload.get("description"), "description")
    url = _normalized_string(payload.get("url"), "url")
    tags = payload.get("tags") or []
    eligibility = payload.get("eligibility") or []
    if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        raise ValueError("Opportunity tags must be a list of strings")
    if not isinstance(eligibility, list) or not all(isinstance(item, str) for item in eligibility):
        raise ValueError("Opportunity eligibility must be a list of strings")

    # Keep every field in the established Opportunity contract. The previous
    # implementation accidentally discarded useful collection metadata.
    n = {
        "title": title,
        "host": _normalize_host(host or ""),
        "source": payload.get("source"),
        "url": _normalize_url(url),
        "description": description or "",
        "prize": payload.get("prize"),
        "deadline": payload.get("deadline"),
        "location": payload.get("location"),
        "online": payload.get("online"),
        "eligibility": [_clean_whitespace(item) for item in eligibility if _clean_whitespace(item)],
        "minimum_age": payload.get("minimum_age"),
        "maximum_age": payload.get("maximum_age"),
        "tags": [_clean_whitespace(tag) for tag in tags if _clean_whitespace(tag)],
        "participants": payload.get("participants"),
        "thumbnail": payload.get("thumbnail"),
    }
    return n
