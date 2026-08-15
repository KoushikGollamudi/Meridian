"""Deterministic coordination layer for source collection cycles.

The scheduler decides which registered sources are due, then delegates all
collection work to :class:`CollectionRunner`. It intentionally does not know
about adapters, strategies, ingestion, cursors, or persistence details.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, List, Optional

from collectors.freshness import is_due
from collectors.runner import CollectionRunner
from source_registry import SourceRegistry, registry as source_registry


@dataclass(frozen=True)
class ScheduledSourceResult:
    """Scheduling and execution outcome for one registered source."""

    source_id: str
    scheduled: bool
    status: str
    collected_count: int = 0
    error: Optional[str] = None


@dataclass(frozen=True)
class SchedulerRunResult:
    """Result of one deterministic scheduling cycle."""

    current_time: datetime
    source_results: List[ScheduledSourceResult]


class CollectionScheduler:
    """Select due sources and execute them through a ``CollectionRunner``.

    Sources are considered in descending ``priority`` order, with normalized
    source identifier as a stable tie-breaker. This makes a scheduling cycle
    deterministic for the same registry and current time.
    """

    def __init__(
        self,
        runner: CollectionRunner | Any | None = None,
        source_registry_instance: SourceRegistry | Any | None = None,
    ) -> None:
        self._runner = runner or CollectionRunner()
        self._source_registry = source_registry_instance or source_registry

    def run_once(self, current_time: datetime | None = None) -> SchedulerRunResult:
        """Run one scheduling cycle at ``current_time`` or the current UTC time."""
        now = self._normalize_current_time(current_time)
        sources = sorted(
            self._source_registry.all(),
            key=lambda source: (-getattr(source, "priority", 0), str(source.identifier).strip().lower()),
        )

        due_sources: List[Any] = []
        non_due_results: dict[str, ScheduledSourceResult] = {}

        for source in sources:
            source_id = str(source.identifier).strip().lower()
            if not getattr(source, "enabled", True):
                non_due_results[source_id] = (
                    ScheduledSourceResult(source_id=source_id, scheduled=False, status="skipped_disabled")
                )
                continue

            try:
                due = is_due(source, current_time=now)
            except Exception as exc:
                non_due_results[source_id] = (
                    ScheduledSourceResult(source_id=source_id, scheduled=False, status="failed", error=str(exc))
                )
                continue

            if not due:
                non_due_results[source_id] = (
                    ScheduledSourceResult(source_id=source_id, scheduled=False, status="skipped_fresh")
                )
                continue

            due_sources.append(source)

        runner_results = self._run_due_sources(due_sources, now)
        runner_by_id = {str(result["source_id"]).strip().lower(): result for result in runner_results}

        source_results: List[ScheduledSourceResult] = []
        for source in sources:
            source_id = str(source.identifier).strip().lower()
            if source_id in non_due_results:
                source_results.append(non_due_results[source_id])
                continue

            runner_result = runner_by_id.get(source_id)
            if runner_result is None:
                source_results.append(
                    ScheduledSourceResult(
                        source_id=source_id,
                        scheduled=True,
                        status="failed",
                        error="Runner returned no result for scheduled source",
                    )
                )
                continue

            source_results.append(
                ScheduledSourceResult(
                    source_id=source_id,
                    scheduled=True,
                    status=runner_result.get("status", "failed"),
                    collected_count=runner_result.get("collected_count", 0),
                    error=runner_result.get("error"),
                )
            )

        return SchedulerRunResult(current_time=now, source_results=source_results)

    def _run_due_sources(self, due_sources: List[Any], now: datetime) -> List[dict]:
        """Delegate due sources to the runner while preserving failure isolation."""
        if not due_sources:
            return []
        try:
            return self._runner.run_due_sources(current_time=now, sources=due_sources)
        except Exception as exc:
            # The standard runner isolates per-source failures. This fallback
            # keeps a custom runner failure visible in the structured cycle
            # result without preventing the scheduler from reporting it.
            return [
                {
                    "source_id": str(source.identifier).strip().lower(),
                    "status": "failed",
                    "collected_count": 0,
                    "error": str(exc),
                }
                for source in due_sources
            ]

    @staticmethod
    def _normalize_current_time(current_time: datetime | None) -> datetime:
        if current_time is None:
            return datetime.now(timezone.utc)
        if current_time.tzinfo is None:
            raise ValueError("current_time must be timezone-aware (UTC)")
        return current_time.astimezone(timezone.utc)


__all__ = ["CollectionScheduler", "ScheduledSourceResult", "SchedulerRunResult"]
