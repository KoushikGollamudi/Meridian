from __future__ import annotations

from typing import List, Dict, Any, Tuple


class DedupResult:
    def __init__(self, uniques: List[Dict[str, Any]], duplicates: List[Dict[str, Any]]):
        self.uniques = uniques
        self.duplicates = duplicates


class OpportunityDeduplicator:
    """Detect duplicates among normalized opportunities.

    Identity hierarchy:
      1. canonical URL (primary)
      2. fallback: (source + normalized title + normalized host) for items without URL

    When no URL, uses fallback identity for deduplication.
    """

    def __init__(
        self,
        existing_index: Dict[str, Dict[str, Any]] | None = None,
        existing_fallback_index: Dict[Tuple[str, str, str], Dict[str, Any]] | None = None,
    ):
        # existing_index maps canonical_url -> record for URL-based lookups
        self.existing_index = existing_index or {}
        # existing_fallback_index maps (source, title, host) -> record for fallback lookups
        self.existing_fallback_index = existing_fallback_index or {}

    def _fallback_key(self, item: Dict[str, Any]) -> Tuple[str, str, str]:
        """Generate deterministic fallback identity key."""
        source = (item.get("source") or "").strip().lower()
        title = (item.get("title") or "").strip().lower()
        host = (item.get("host") or "").strip().lower()
        return (source, title, host)

    def deduplicate(self, items: List[Dict[str, Any]]) -> DedupResult:
        """Deduplicate items against existing index and each other.

        Returns:
            DedupResult with uniques (to be ingested) and duplicates (with reasons)
        """
        uniques: List[Dict[str, Any]] = []
        duplicates: List[Dict[str, Any]] = []

        seen_urls = set(self.existing_index.keys())
        seen_fallback = set(self.existing_fallback_index.keys())

        for it in items:
            url = it.get("url")
            fallback_key = self._fallback_key(it)

            # Check URL identity first (primary)
            if url:
                if url in seen_urls:
                    duplicates.append({"reason": "url_exists_in_store", "item": it, "existing": self.existing_index.get(url)})
                    continue

                # Check if URL duplicate within this batch
                if url in [i.get("url") for i in uniques if i.get("url")]:
                    duplicates.append({"reason": "url_duplicate_in_batch", "item": it})
                    continue

                # New unique URL
                uniques.append(it)
                seen_urls.add(url)
                continue

            # No URL: use fallback identity (source + title + host)
            if fallback_key in seen_fallback or fallback_key in self.existing_fallback_index:
                duplicates.append({"reason": "fallback_identity_duplicate", "item": it})
                continue

            # Check batch-level fallback duplicates
            if fallback_key in [self._fallback_key(i) for i in uniques if not i.get("url")]:
                duplicates.append({"reason": "fallback_identity_duplicate_in_batch", "item": it})
                continue

            # New unique fallback identity
            uniques.append(it)
            seen_fallback.add(fallback_key)

        return DedupResult(uniques=uniques, duplicates=duplicates)

        return DedupResult(uniques=uniques, duplicates=duplicates)
