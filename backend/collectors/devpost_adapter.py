"""Devpost adapter wrapper that uses the existing Devpost pipeline."""

from __future__ import annotations

from typing import Any, List

from collectors.base import SourceAdapter
from models.opportunity import Opportunity
from collectors.cursor import get as get_cursor, set as set_cursor
from datetime import datetime, timezone
from collectors.strategy import ScraperStrategy, ApiStrategy, get_strategies_for_source
from collectors.strategy_executor import StrategyExecutor


class DevpostAdapter(SourceAdapter):
    """Adapter that wraps the existing Devpost collector/parser pipeline.

    It delegates to `devpost_scraper.run_devpost_pipeline` to perform collection
    and parsing, returning a list of `Opportunity` objects. Tests should mock
    the underlying call to avoid network access.
    """

    def __init__(self, source_def: Any) -> None:
        self._source_def = source_def
        # declare the adapter's primary collection strategy
        # adapters should expose which strategy they use so the runner can
        # reason about hybrid sourcing and fallbacks.
        self.collection_strategy = ScraperStrategy()
        # Executor used to attempt multiple strategies in order
        self._executor = StrategyExecutor()

    def execute_with_strategies(self, strategies: list) -> Any:
        """Execute the provided ordered strategies for this source.

        `strategies` is a list of `CollectionStrategy` instances in priority
        order. For each strategy we must provide a callable that performs the
        collection for that strategy. The API strategy is a stub that raises
        NotImplementedError until implemented; the scraper strategy invokes
        the existing Devpost pipeline.
        """
        # Build strategy -> callable mapping
        callables: list[tuple] = []

        # Import here so tests can patch run_devpost_pipeline
        from devpost_scraper import run_devpost_pipeline

        # The scraper callable encapsulates the existing behavior.
        def _scraper_callable():
            opportunities = list(run_devpost_pipeline())
            # Preserve existing incremental logic (detect which items are new)
            from collectors.cursor import get as _get_cursor

            cursor = _get_cursor(str(self._source_def.identifier))
            if not cursor or not cursor.cursor_value:
                return opportunities

            cursor_value = cursor.cursor_value
            new_items = []
            found = False
            for opp in opportunities:
                if getattr(opp, "url", None) == cursor_value:
                    found = True
                    break
                new_items.append(opp)

            if not found:
                return opportunities

            return new_items

        for strat in strategies:
            if strat.name == "scraper":
                callables.append((strat, _scraper_callable))
            else:
                # API / community strategies are not implemented yet; provide
                # a callable that raises to signal a failure that should be
                # caught by the executor and cause a fallback.
                def _not_impl():
                    raise NotImplementedError(f"Strategy '{strat.name}' not implemented for source '{self.source_id}'")

                callables.append((strat, _not_impl))

        result = self._executor.execute(self._source_def, callables)

        # Offer a conservative proposed cursor (first URL in returned items)
        try:
            urls = [getattr(o, "url", None) for o in result.opportunities if getattr(o, "url", None)]
            if urls:
                if result.metadata is None:
                    result.metadata = {}
                result.metadata["proposed_cursor"] = urls[0]
        except Exception:
            pass

        return result

    @property
    def source_id(self) -> str:
        return str(self._source_def.identifier)

    def collect(self) -> List[Opportunity]:
        if not getattr(self._source_def, "enabled", True):
            raise RuntimeError(f"Source '{self.source_id}' is disabled")
        # Import here so tests can patch `devpost_scraper.run_devpost_pipeline`
        # before the adapter is exercised.
        from devpost_scraper import run_devpost_pipeline

        # Encapsulate the existing collection logic in a callable so the
        # `ScraperStrategy` can standardize the result. This preserves the
        # adapter's behavior while allowing the runner to reason about which
        # strategy produced the data.
        def _collect_impl() -> List[Opportunity]:
            opportunities = run_devpost_pipeline()
            opportunities = list(opportunities)
            # Determine stable identifier for opportunities: use `url` field
            cursor = get_cursor(self.source_id)
            if not cursor or not cursor.cursor_value:
                return opportunities

            cursor_value = cursor.cursor_value
            new_items: List[Opportunity] = []
            found_cursor = False
            for opp in opportunities:
                if getattr(opp, "url", None) == cursor_value:
                    found_cursor = True
                    break
                new_items.append(opp)

            if not found_cursor:
                return opportunities

            return new_items

        # Determine whether this collection is incremental (cursor exists)
        cursor = get_cursor(self.source_id)
        incremental = bool(cursor and cursor.cursor_value)

        result = self.collection_strategy.wrap_collection(_collect_impl, self._source_def, incremental=incremental)

        if not result.success:
            raise RuntimeError(f"Collection failed for {self.source_id}: {result.error}")

        return result.opportunities


__all__ = ["DevpostAdapter"]
