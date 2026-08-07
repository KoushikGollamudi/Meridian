"""Shared contract for recommendation analyzers."""

from __future__ import annotations

from typing import Any, Protocol


class Analyzer(Protocol):
    """A deterministic analyzer that contributes to a recommendation."""

    def analyze(self, user: Any, opportunity: Any) -> dict[str, Any]:
        """Return a standardized analysis payload for the engine."""
        ...
