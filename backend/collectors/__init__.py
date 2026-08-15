"""Collectors package: adapter registry and factory."""

from __future__ import annotations

from typing import Dict, Type

from source_registry import registry as source_registry


ADAPTERS: Dict[str, Type] = {}


class AdapterNotFoundError(Exception):
    pass


class DisabledSourceError(Exception):
    pass


def register_adapter(identifier: str, adapter_cls: Type) -> None:
    ADAPTERS[str(identifier).strip().lower()] = adapter_cls


def get_adapter(identifier: str):
    key = str(identifier).strip().lower()
    try:
        source_def = source_registry.get(key)
    except KeyError:
        raise AdapterNotFoundError(f"No source registered with identifier '{identifier}'")

    if not source_def.enabled:
        raise DisabledSourceError(f"Source '{identifier}' is disabled")

    adapter_cls = ADAPTERS.get(key)
    if not adapter_cls:
        raise AdapterNotFoundError(f"No adapter registered for source '{identifier}'")

    return adapter_cls(source_def)


__all__ = ["register_adapter", "get_adapter", "AdapterNotFoundError", "DisabledSourceError"]

# Auto-register built-in adapters here to make them available on import.
# Importing adapters is done inside a try/except to avoid failing imports
# when optional dependencies or environments are missing.
try:
    from .devpost_adapter import DevpostAdapter  # type: ignore

    try:
        # Use the normalized identifier used by the source registry
        register_adapter("devpost", DevpostAdapter)
    except Exception:
        # If registration fails for some reason, do not block import
        pass
except Exception:
    # If the adapter module cannot be imported (missing deps), skip auto-registration
    pass
"""Collectors package for Meridian."""
