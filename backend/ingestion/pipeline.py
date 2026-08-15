from __future__ import annotations

from typing import List, Dict, Any, Tuple
from .normalizer import normalize_opportunity
from .deduplicator import OpportunityDeduplicator
from .store import OpportunityStore


class IngestionResult:
    """Result of an ingestion pipeline run.

    Semantics:
    - received: number of raw items submitted
    - ingested: number of unique canonical opportunities stored (deduplicated count)
    - duplicates: number of items identified as duplicates
    - failed: number of items that failed normalization or other processing
    - errors: list of error messages from failed items
    - proposed_cursor: optional stable identifier from latest item in batch
    """

    def __init__(
        self,
        received: int,
        ingested: int,
        duplicates: int,
        failed: int,
        errors: List[str],
        proposed_cursor: str | None = None,
    ):
        self.received = received
        self.ingested = ingested
        self.duplicates = duplicates
        self.failed = failed
        self.errors = errors
        self.proposed_cursor = proposed_cursor


class IngestionPipeline:
    """Orchestrate opportunity normalization, deduplication, and storage.

    Pipeline stages:
    1. Normalization: convert raw items to canonical dicts
    2. Deduplication: detect duplicates within batch and against store
    3. Storage: upsert canonical opportunities to persistent store

    Empty collection handling:
    - Empty collections are processed normally
    - No opportunities are stored
    - Pipeline considers this a success (no errors)
    - Cursor advancement is left to caller (runner)
    """

    def __init__(self, store: OpportunityStore | None = None) -> None:
        self.store = store or OpportunityStore()

    def ingest(self, source_def: Any, opportunities: List[Any]) -> IngestionResult:
        """Ingest and store opportunities from a collection.

        Args:
            source_def: source registry definition
            opportunities: list of raw opportunity items

        Returns:
            IngestionResult with counts and proposed cursor
        """
        received = len(opportunities or [])
        errors: List[str] = []

        # Stage 1: Normalize all items
        normalized = []
        for o in opportunities:
            try:
                nd = normalize_opportunity(o)
                normalized.append(nd)
            except Exception as exc:
                errors.append(str(exc))

        # Stage 2: Deduplicate against existing store
        deduper = OpportunityDeduplicator(
            existing_index={k: v.to_dict() for k, v in (self.store._by_url.items() if hasattr(self.store, "_by_url") else {})},
            existing_fallback_index={k: v.to_dict() for k, v in (self.store._by_fallback.items() if hasattr(self.store, "_by_fallback") else {})},
        )
        dedup = deduper.deduplicate(normalized)

        # Stage 3: Store new records and merge duplicate updates. A duplicate
        # is not a new ingestion, but it can contain richer information for an
        # existing record and must therefore reach the store's merge policy.
        items_to_store = dedup.uniques + [duplicate["item"] for duplicate in dedup.duplicates]
        try:
            self.store.save_many(items_to_store)
        except Exception:
            # Storage errors are catastrophic: the runner must not advance its
            # cursor or freshness state after an incomplete write.
            raise

        # Determine proposed cursor: first URL from normalized batch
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
