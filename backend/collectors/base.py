"""Base adapter interface for source collectors."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class SourceAdapter(ABC):
    """Abstract base class for source adapters.

    Minimal contract:
      - `source_id` property exposing the source identifier
      - `collect()` method returning raw collected data
    """

    @property
    @abstractmethod
    def source_id(self) -> str:
        raise NotImplementedError()

    @abstractmethod
    def collect(self) -> Any:
        """Collect raw source data. Implementation returns source-specific raw data."""
        raise NotImplementedError()


__all__ = ["SourceAdapter"]
