"""Source registry for Meridian.

This module defines a small, deterministic registry for external opportunity
sources. It provides a `SourceDefinition` dataclass, a `SourceRegistry` for
registering and retrieving sources by identifier, and a few compatibility
helpers used by existing code (for example `get_all_sources`).

This is intentionally minimal and validates inputs strictly so invalid
definitions fail loudly during development.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


ALLOWED_SOURCE_TYPES = {"api", "scraper", "community"}
ALLOWED_STRATEGIES = {"api", "scraper", "community"}
ALLOWED_UPDATE_TIERS = {"instant", "frequent", "deep"}


@dataclass(frozen=True)
class SourceDefinition:
    name: str
    identifier: str
    source_type: str
    base_url: Optional[str] = None
    enabled: bool = True
    priority: int = 50
    update_tier: str = "frequent"
    # Optional ordered list of strategy identifiers (e.g. ["api","scraper"]).
    # If omitted the register() logic will default it to [source_type].
    strategies: Optional[List[str]] = None


class SourceRegistry:
    """A simple registry for SourceDefinition objects.

    Usage:
        registry = SourceRegistry()
        registry.register(source_def)
        registry.get("devpost")
        registry.all()
    """

    def __init__(self) -> None:
        self._sources: Dict[str, SourceDefinition] = {}

    def register(self, source: SourceDefinition) -> None:
        if not source.identifier or not str(source.identifier).strip():
            raise ValueError("SourceDefinition must include a non-empty identifier")

        identifier = str(source.identifier).strip().lower()

        if identifier in self._sources:
            raise ValueError(f"Duplicate source identifier: {identifier}")

        if source.source_type not in ALLOWED_SOURCE_TYPES:
            raise ValueError(
                f"Unsupported source_type '{source.source_type}', allowed: {sorted(ALLOWED_SOURCE_TYPES)}"
            )

        if source.update_tier not in ALLOWED_UPDATE_TIERS:
            raise ValueError(
                f"Unsupported update_tier '{source.update_tier}', allowed: {sorted(ALLOWED_UPDATE_TIERS)}"
            )

        # Normalize and validate strategies. If not provided, default to [source_type].
        strategies = getattr(source, "strategies", None)
        if strategies is None:
            strategies = [source.source_type]

        if not isinstance(strategies, list) or len(strategies) == 0:
            raise ValueError("SourceDefinition.strategies must be a non-empty list of strategy identifiers")

        normalized = []
        seen = set()
        for s in strategies:
            if not isinstance(s, str) or not s.strip():
                raise ValueError("Strategy identifiers must be non-empty strings")
            v = s.strip().lower()
            if v in seen:
                raise ValueError(f"Duplicate strategy identifier: {v}")
            if v not in ALLOWED_STRATEGIES:
                raise ValueError(f"Unsupported strategy '{v}', allowed: {sorted(ALLOWED_STRATEGIES)}")
            normalized.append(v)
            seen.add(v)

        # Ensure source_type is included in the strategies to avoid inconsistent configs.
        if source.source_type not in normalized:
            raise ValueError(
                f"Inconsistent configuration: source_type '{source.source_type}' must appear in strategies {normalized}"
            )

        # Create a normalized SourceDefinition to store in the registry so
        # callers retrieving definitions receive normalized strategy lists.
        source = SourceDefinition(
            name=source.name,
            identifier=source.identifier,
            source_type=source.source_type,
            base_url=source.base_url,
            enabled=source.enabled,
            priority=source.priority,
            update_tier=source.update_tier,
            strategies=normalized,
        )

        # Store under normalized identifier
        self._sources[identifier] = source

    def get(self, identifier: str) -> SourceDefinition:
        key = str(identifier).strip().lower()
        if key not in self._sources:
            raise KeyError(f"Source '{identifier}' not found in registry")
        return self._sources[key]

    def all(self) -> List[SourceDefinition]:
        return list(self._sources.values())


# Module-level registry for convenience
registry = SourceRegistry()


def register(source: SourceDefinition) -> None:
    registry.register(source)


def get(identifier: str) -> SourceDefinition:
    return registry.get(identifier)


def all_sources() -> List[SourceDefinition]:
    return registry.all()


def get_all_sources() -> List[str]:
    """Backward-compatible helper used by existing code.

    Returns a list of source names (strings).
    """
    return [s.name for s in registry.all()]


# Register Devpost as the first source (scraper, frequent)
try:
    register(
        SourceDefinition(
            name="Devpost",
            identifier="devpost",
            source_type="scraper",
            strategies=["api", "scraper"],
            base_url="https://devpost.com",
            enabled=True,
            priority=100,
            update_tier="frequent",
        )
    )
except Exception:
    # In module import contexts during tests we prefer import-time
    # idempotence; re-raise only on unexpected errors.
    raise
