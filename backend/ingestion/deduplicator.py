from __future__ import annotations

from typing import List, Dict, Any, Tuple


class DedupResult:
    def __init__(self, uniques: List[Dict[str, Any]], duplicates: List[Dict[str, Any]]):
        self.uniques = uniques
        self.duplicates = duplicates


class OpportunityDeduplicator:
    """Detect duplicates among normalized opportunities.

    Hierarchy:
      1. canonical URL
      2. (source + external id) -- not currently implemented in model
      3. normalized title + normalized host
    """

    def __init__(self, existing_index: Dict[str, Dict[str, Any]] | None = None):
        # existing_index maps canonical_url -> record
        self.existing_index = existing_index or {}

    def deduplicate(self, items: List[Dict[str, Any]]) -> DedupResult:
        uniques: List[Dict[str, Any]] = []
        duplicates: List[Dict[str, Any]] = []

        seen_urls = set(self.existing_index.keys())
        seen_title_host = set()

        for it in items:
            url = it.get("url")
            title = (it.get("title") or "").strip().lower()
            host = (it.get("host") or "").strip().lower()

            if url and url in seen_urls:
                duplicates.append({"reason": "url_exists", "item": it, "existing": self.existing_index.get(url)})
                continue

            if url and url in [u for u in seen_urls]:
                duplicates.append({"reason": "url_duplicate_in_batch", "item": it})
                continue

            if url:
                # Accept as unique and record url
                uniques.append(it)
                seen_urls.add(url)
                seen_title_host.add((title, host))
                continue

            # No URL: fallback to title+host
            key = (title, host)
            if key in seen_title_host:
                duplicates.append({"reason": "title_host_duplicate", "item": it})
                continue

            uniques.append(it)
            seen_title_host.add(key)

        return DedupResult(uniques=uniques, duplicates=duplicates)
