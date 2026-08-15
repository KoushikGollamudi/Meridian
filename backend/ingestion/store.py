from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Any, Optional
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
                self._all: List[Opportunity] = ops
            except Exception:
                self._by_url = {}
                self._all = []
        else:
            self._by_url = {}
            self._all = []

    def all(self) -> List[Opportunity]:
        return list(self._all)

    def get_by_url(self, url: str) -> Optional[Opportunity]:
        return self._by_url.get(url)

    def save_many(self, opportunities: List[Dict[str, Any]]) -> None:
        """Merge and save opportunities.

        `opportunities` is a list of normalized dicts. Merge into existing
        records using conservative update semantics.
        """
        for nd in opportunities:
            url = nd.get("url")
            if url and url in self._by_url:
                # merge fields conservatively
                existing = self._by_url[url]
                merged = self._merge_existing(existing, nd)
                # replace in storage list
                for i, op in enumerate(self._all):
                    if getattr(op, "url", None) == url:
                        self._all[i] = merged
                        break
                self._by_url[url] = merged
            else:
                # create new Opportunity
                op = Opportunity.from_dict(nd)
                self._all.append(op)
                if getattr(op, "url", None):
                    self._by_url[op.url] = op

        # persist full list
        save_opportunities(self._all, self.path)

    def _merge_existing(self, existing: Opportunity, nd: Dict[str, Any]) -> Opportunity:
        # For each field, if new value is non-empty and existing is empty, adopt it.
        ex = existing.to_dict()
        merged = {}
        for k, v in ex.items():
            newv = nd.get(k, None)
            if (not v or v == "") and newv:
                merged[k] = newv
            else:
                merged[k] = v

        return Opportunity.from_dict(merged)
