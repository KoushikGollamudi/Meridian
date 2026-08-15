from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from models.opportunity import Opportunity
from utils.json_storage import save_opportunities, load_opportunities


class OpportunityStore:
    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else Path(__file__).parent.parent / "data" / "opportunities.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                ops = load_opportunities(self.path)
                self._by_url: Dict[str, Opportunity] = {op.url: op for op in ops if getattr(op, "url", None)}
                # Fallback identity index: (source, title, host) -> Opportunity
                self._by_fallback: Dict[Tuple[str, str, str], Opportunity] = {}
                for op in ops:
                    if not getattr(op, "url", None):
                        key = self._fallback_key(op)
                        self._by_fallback[key] = op
                self._all: List[Opportunity] = ops
            except Exception:
                self._by_url = {}
                self._by_fallback = {}
                self._all = []
        else:
            self._by_url = {}
            self._by_fallback = {}
            self._all = []

    def _fallback_key(self, op: Opportunity | Dict[str, Any]) -> Tuple[str, str, str]:
        """Generate deterministic fallback identity key."""
        if isinstance(op, dict):
            source = (op.get("source") or "").strip().lower()
            title = (op.get("title") or "").strip().lower()
            host = (op.get("host") or "").strip().lower()
        else:
            source = (getattr(op, "source", None) or "").strip().lower()
            title = (getattr(op, "title", None) or "").strip().lower()
            host = (getattr(op, "host", None) or "").strip().lower()
        return (source, title, host)

    def all(self) -> List[Opportunity]:
        """Return all opportunities sorted by URL (deterministic ordering)."""
        return sorted(list(self._all), key=lambda o: (getattr(o, "url", None) or ""))

    def get_by_url(self, url: str) -> Optional[Opportunity]:
        return self._by_url.get(url)

    def get_by_fallback_identity(self, source: str, title: str, host: str) -> Optional[Opportunity]:
        """Lookup by fallback identity: (source, title, host)."""
        key = self._fallback_key({"source": source, "title": title, "host": host})
        return self._by_fallback.get(key)

    def _find_existing(self, nd: Dict[str, Any]) -> Optional[Opportunity]:
        """Find an existing record using the incoming record's identity type."""
        url = nd.get("url")
        if url:
            return self._by_url.get(url)

        return self._by_fallback.get(self._fallback_key(nd))

    def save_many(self, opportunities: List[Dict[str, Any]]) -> None:
        """Upsert opportunities with deterministic merge semantics.

        For each incoming normalized dict:
        1. Find existing record by URL or fallback identity
        2. Merge if found using conservative semantics
        3. Insert if not found
        4. Persist results with deterministic ordering
        """
        for nd in opportunities:
            existing = self._find_existing(nd)
            if existing:
                # Merge with existing record
                merged = self._merge_existing(existing, nd)
                # Update in-memory indices
                url = existing.url
                if url:
                    self._by_url[url] = merged
                key = self._fallback_key(existing)
                if key in self._by_fallback:
                    self._by_fallback[key] = merged
                # Update in list
                for i, op in enumerate(self._all):
                    if op is existing or (getattr(op, "url", None) == url if url else self._fallback_key(op) == key):
                        self._all[i] = merged
                        break
            else:
                # Create new Opportunity from normalized dict
                op = Opportunity.from_dict(nd)
                self._all.append(op)
                # Index by URL or fallback
                url = getattr(op, "url", None)
                if url:
                    self._by_url[url] = op
                else:
                    key = self._fallback_key(op)
                    self._by_fallback[key] = op

        # Persist full list (sorted for deterministic ordering)
        sorted_ops = sorted(self._all, key=lambda o: (getattr(o, "url", None) or ""))
        save_opportunities(sorted_ops, self.path)

    def _merge_existing(self, existing: Opportunity, nd: Dict[str, Any]) -> Opportunity:
        """Merge incoming data with existing record using conservative semantics.

        Rules:
        - Never replace useful existing data with empty/None values
        - Prefer richer/longer strings and lists
        - Preserve existing values unless incoming is strictly better
        - Keep source identity intact
        """
        ex = existing.to_dict()
        merged = {}

        identity_fields = {"source", "url"}
        for k, v in ex.items():
            newv = nd.get(k, None)

            # Source and URL define record identity. Do not change a known
            # identity based on a later collector's conflicting value.
            if k in identity_fields and v:
                merged[k] = v
                continue

            # Handle None explicitly
            if newv is None:
                merged[k] = v
                continue

            # Handle empty string
            if newv == "":
                merged[k] = v
                continue

            # Handle empty lists
            if isinstance(newv, list) and not newv:
                merged[k] = v if v else []
                continue

            # Handle non-empty lists: merge them
            if isinstance(newv, list) and newv:
                if isinstance(v, list) and v:
                    # Combine and deduplicate: preserve all items
                    combined = list(v) if v else []
                    for item in newv:
                        if item not in combined:
                            combined.append(item)
                    merged[k] = combined
                else:
                    # Existing is empty/not a list, use new value
                    merged[k] = newv
                continue

            # For textual fields, prefer the richer non-empty value. This is
            # deliberately generic so descriptions and future text fields use
            # the same conservative policy.
            if isinstance(newv, str) and isinstance(v, str):
                # Keep the longer/more complete string
                merged[k] = newv if len(newv) >= len(v) else v
                continue

            # For other values (int, bool, etc), prefer new if it exists
            if isinstance(v, type(newv)):
                # Same type: keep existing if new is default/empty-like
                if newv:
                    merged[k] = newv
                else:
                    merged[k] = v
                continue

            # Type mismatch: prefer existing to maintain schema
            merged[k] = v if v else newv

        return Opportunity.from_dict(merged)

    def upsert(self, opportunity: Dict[str, Any] | Opportunity) -> None:
        """Insert or update a single opportunity."""
        if isinstance(opportunity, Opportunity):
            nd = opportunity.to_dict()
        else:
            nd = opportunity
        self.save_many([nd])
