from __future__ import annotations

from typing import List, Dict, Any, Tuple
from .normalizer import normalize_opportunity
from .deduplicator import OpportunityDeduplicator
from .store import OpportunityStore


class IngestionResult:
    def __init__(self, received: int, ingested: int, duplicates: int, failed: int, errors: List[str], proposed_cursor: str | None = None):
        self.received = received
        self.ingested = ingested
        self.duplicates = duplicates
        self.failed = failed
        self.errors = errors
        self.proposed_cursor = proposed_cursor


class IngestionPipeline:
    def __init__(self, store: OpportunityStore | None = None) -> None:
        self.store = store or OpportunityStore()

    def ingest(self, source_def: Any, opportunities: List[Any]) -> IngestionResult:
        received = len(opportunities or [])
        errors: List[str] = []

        normalized = []
        for o in opportunities:
            try:
                nd = normalize_opportunity(o)
                normalized.append(nd)
            except Exception as exc:
                errors.append(str(exc))

        deduper = OpportunityDeduplicator(existing_index={k: v.to_dict() for k, v in (self.store._by_url.items() if hasattr(self.store, "_by_url") else {})})
        dedup = deduper.deduplicate(normalized)

        # save uniques
        try:
            self.store.save_many(dedup.uniques)
        except Exception as exc:
            # catastrophic
            raise

        # determine proposed cursor: newest URL from the batch if any
        proposed_cursor = None
        for nd in normalized:
            if nd.get("url"):
                proposed_cursor = nd.get("url")
                break

        return IngestionResult(
            received=received,
            ingested=len(dedup.uniques),
            duplicates=len(dedup.duplicates),
            failed=len(errors),
            errors=errors,
            proposed_cursor=proposed_cursor,
        )
