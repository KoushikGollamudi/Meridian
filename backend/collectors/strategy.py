"""Collection strategy abstractions for Meridian collectors.

This module provides a small, focused abstraction around the different ways
we can collect opportunities from a source (API, scraper, community). It is
intentionally lightweight: strategies are primarily wrappers around a
callable that performs the real collection work. The wrapper standardizes the
result into a `CollectionResult` that the runner and adapters can inspect.

The design prioritizes being easy to integrate into existing adapters while
making it straightforward to add API-based or community-based implementations
later without changing adapter wiring.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional


@dataclass
class CollectionResult:
    source_id: str
    strategy: str
    opportunities: List[Any]
    success: bool
    error: Optional[str]
    incremental: bool
    collected_at: datetime
    metadata: Dict[str, Any] = None


class CollectionStrategy(ABC):
    """Abstract base for collection strategies.

    Concrete subclasses should provide a stable `name` and can override
    behaviour if needed. The default `wrap_collection` implementation
    executes a provided callable and converts the outcome into a
    `CollectionResult`.
    """

    name: str

    def wrap_collection(self, collect_fn: Callable[[], List[Any]], source_def: Any, incremental: bool = False) -> CollectionResult:
        collected_at = datetime.now(timezone.utc)
        try:
            opportunities = list(collect_fn() or [])
            return CollectionResult(
                source_id=str(getattr(source_def, "identifier", "unknown")),
                strategy=self.name,
                opportunities=opportunities,
                success=True,
                error=None,
                incremental=incremental,
                collected_at=collected_at,
                metadata={},
            )
        except Exception as exc:  # capture implementation errors
            return CollectionResult(
                source_id=str(getattr(source_def, "identifier", "unknown")),
                strategy=self.name,
                opportunities=[],
                success=False,
                error=str(exc),
                incremental=incremental,
                collected_at=collected_at,
                metadata={},
            )


class ApiStrategy(CollectionStrategy):
    name = "api"

    # API strategy is a stub for now; behaviour will be implemented once a
    # source exposes a structured API. The base `wrap_collection` behaviour
    # is sufficient for early testing.


class ScraperStrategy(CollectionStrategy):
    name = "scraper"


class CommunityStrategy(CollectionStrategy):
    name = "community"


# Mapping helpers
def get_strategies_for_source(source_def: Any) -> List[CollectionStrategy]:
    """Translate a SourceDefinition's `strategies` list into strategy instances.

    The `SourceDefinition` is expected to include a normalized, non-empty
    `strategies` attribute (a list of identifiers). This function will map
    identifiers to concrete `CollectionStrategy` instances while preserving
    order. It does not special-case particular sources.
    """
    strategies = getattr(source_def, "strategies", None)
    if strategies is None:
        # Defensive fallback: use source_type if strategies were omitted.
        strategies = [getattr(source_def, "source_type", None)]

    if not isinstance(strategies, list) or len(strategies) == 0:
        raise ValueError("source_def must provide a non-empty `strategies` list")

    mapping = {"api": ApiStrategy, "scraper": ScraperStrategy, "community": CommunityStrategy}

    instances: List[CollectionStrategy] = []
    for s in strategies:
        key = str(s).strip().lower()
        if key not in mapping:
            raise ValueError(f"Unsupported strategy identifier '{s}'")
        instances.append(mapping[key]())

    return instances


__all__ = [
    "CollectionStrategy",
    "CollectionResult",
    "ApiStrategy",
    "ScraperStrategy",
    "CommunityStrategy",
    "get_strategies_for_source",
]
