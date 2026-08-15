"""Collection runner that orchestrates adapters and freshness checks.

This module provides a deterministic, synchronous runner that can be called
explicitly to collect data from sources that are due according to the
freshness rules. It intentionally does not implement any scheduling.
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from typing import Any, Dict, List

from source_registry import registry as source_registry
from collectors import get_adapter, AdapterNotFoundError
from collectors.freshness import (
    is_due,
    record_success,
    record_failure,
)
from collectors.strategy import get_strategies_for_source



class CollectionRunner:
    """Run collection for due sources using registered adapters.

    Usage:
        runner = CollectionRunner()
        results = runner.run_due_sources()
    """

    def run_due_sources(self, current_time: datetime | None = None) -> List[Dict[str, Any]]:
        if current_time is None:
            now = datetime.now(timezone.utc)
        else:
            if current_time.tzinfo is None:
                raise ValueError("current_time must be timezone-aware (UTC)")
            now = current_time.astimezone(timezone.utc)

        results: List[Dict[str, Any]] = []

        sources = source_registry.all()

        for source in sources:
            source_id = str(source.identifier).strip().lower()

            # Skip disabled sources early
            if not getattr(source, "enabled", True):
                results.append({"source_id": source_id, "status": "skipped", "collected_count": 0, "error": None})
                continue

            try:
                due = is_due(source, current_time=now)
            except Exception as exc:
                results.append({"source_id": source_id, "status": "failed", "collected_count": 0, "error": str(exc)})
                continue

            if not due:
                results.append({"source_id": source_id, "status": "skipped", "collected_count": 0, "error": None})
                continue

            # Resolve adapter
            try:
                adapter = get_adapter(source_id)
            except AdapterNotFoundError as exc:
                # Adapter missing is a failure for this source, continue to others
                results.append({"source_id": source_id, "status": "failed", "collected_count": 0, "error": str(exc)})
                continue
            except Exception as exc:
                results.append({"source_id": source_id, "status": "failed", "collected_count": 0, "error": str(exc)})
                continue

            # Perform collection + ingestion
            try:
                # Determine collected items via adapter (with hybrid strategies)
                if hasattr(adapter, "execute_with_strategies"):
                    strategies = get_strategies_for_source(source)
                    result = adapter.execute_with_strategies(strategies)
                    if not result.success:
                        raise RuntimeError(f"Collection failed: {result.error}")
                    collected = result.opportunities
                    proposed_cursor = result.metadata.get("proposed_cursor") if getattr(result, "metadata", None) else None
                else:
                    collected = adapter.collect()
                    # determine a proposed cursor conservatively
                    proposed_cursor = None
                    try:
                        if collected:
                            proposed_cursor = next((getattr(o, "url", None) for o in collected if getattr(o, "url", None)), None)
                    except Exception:
                        proposed_cursor = None

                # Run ingestion pipeline if items look like opportunities.
                from ingestion.pipeline import IngestionPipeline

                def _is_structured(item):
                    from models.opportunity import Opportunity as _O

                    return isinstance(item, _O) or hasattr(item, "to_dict") or isinstance(item, dict)

                if collected and all(_is_structured(x) for x in collected):
                    pipeline = IngestionPipeline()
                    ingestion_result = pipeline.ingest(source, collected or [])
                else:
                    # Non-structured collectors — treat as collected without ingestion
                    ingestion_result = type(
                        "IR",
                        (),
                        {"received": len(collected or []), "ingested": len(collected or []), "duplicates": 0, "failed": 0, "errors": []},
                    )()

                # If ingestion had failures but not catastrophic, accept partial successes
                if ingestion_result.failed > 0 and ingestion_result.ingested == 0:
                    # treat as failure
                    raise RuntimeError(f"Ingestion failed: {ingestion_result.errors}")

                # On ingestion success (including partial), update cursor and record success
                if proposed_cursor:
                    from collectors.cursor import set as set_cursor

                    set_cursor(source_id, proposed_cursor, now)

                record_success(source_id, now)
                results.append({"source_id": source_id, "status": "collected", "collected_count": ingestion_result.ingested, "error": None})
            except Exception as exc:
                # Ingestion or collection failed — record failure and continue
                try:
                    record_failure(source_id, now)
                except Exception:
                    pass
                results.append({"source_id": source_id, "status": "failed", "collected_count": 0, "error": str(exc)})
            # Perform collection + ingestion
            try:
                # Determine collected items via adapter (with hybrid strategies)
                if hasattr(adapter, "execute_with_strategies"):
                    strategies = get_strategies_for_source(source)
                    result = adapter.execute_with_strategies(strategies)
                    if not result.success:
                        raise RuntimeError(f"Collection failed: {result.error}")
                    collected = result.opportunities
                    proposed_cursor = result.metadata.get("proposed_cursor") if getattr(result, "metadata", None) else None
                else:
                    collected = adapter.collect()
                    # determine a proposed cursor conservatively
                    proposed_cursor = None
                    try:
                        if collected:
                            proposed_cursor = next((getattr(o, "url", None) for o in collected if getattr(o, "url", None)), None)
                    except Exception:
                        proposed_cursor = None

                # Run ingestion pipeline
                from ingestion.pipeline import IngestionPipeline

                pipeline = IngestionPipeline()
                ingestion_result = pipeline.ingest(source, collected or [])

                # If ingestion had failures but not catastrophic, accept partial successes
                if ingestion_result.failed > 0 and ingestion_result.ingested == 0:
                    # treat as failure
                    raise RuntimeError(f"Ingestion failed: {ingestion_result.errors}")

                # On ingestion success (including partial), update cursor and record success
                if proposed_cursor:
                    from collectors.cursor import set as set_cursor

                    set_cursor(source_id, proposed_cursor, now)

                record_success(source_id, now)
                results.append({"source_id": source_id, "status": "collected", "collected_count": ingestion_result.ingested, "error": None})
            except Exception as exc:
                # Ingestion or collection failed — record failure and continue
                try:
                    record_failure(source_id, now)
                except Exception:
                    pass
                results.append({"source_id": source_id, "status": "failed", "collected_count": 0, "error": str(exc)})

        return results


__all__ = ["CollectionRunner"]
