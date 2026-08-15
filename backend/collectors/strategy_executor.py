"""Execute an ordered list of collection strategies for a source.

The executor attempts each strategy in order and returns the first
successful `CollectionResult`. If all strategies fail, it returns a
failed `CollectionResult` that includes the history of attempts in
`metadata["attempts"]`.
"""

from __future__ import annotations

from typing import Any, Callable, List
from collectors.strategy import CollectionStrategy, CollectionResult
from datetime import datetime, timezone


class StrategyExecutor:
    def __init__(self) -> None:
        pass

    def execute(self, source_def: Any, strategy_callables: List[tuple[CollectionStrategy, Callable[[], list]]]) -> CollectionResult:
        """Execute strategies in order.

        `strategy_callables` is a list of (strategy_instance, callable) tuples.
        Each callable should perform the collection work for that strategy and
        return a list of opportunities. The callable is executed via the
        strategy's `wrap_collection` to standardize results.
        """
        attempts = []

        last_result: CollectionResult | None = None
        for strat, fn in strategy_callables:
            # Use the strategy to wrap the callable into a CollectionResult
            result = strat.wrap_collection(fn, source_def, incremental=False)
            attempts.append({
                "strategy": strat.name,
                "success": result.success,
                "error": result.error,
                "collected_at": result.collected_at.isoformat(),
            })

            last_result = result

            if result.success:
                # Attach attempt history and return
                if last_result.metadata is None:
                    last_result.metadata = {}
                last_result.metadata["attempts"] = attempts
                return last_result

        # If we reach here, all strategies failed. Consolidate errors.
        if last_result is None:
            # No strategies provided
            now = datetime.now(timezone.utc)
            return CollectionResult(
                source_id=str(getattr(source_def, "identifier", "unknown")),
                strategy="none",
                opportunities=[],
                success=False,
                error="no strategies provided",
                incremental=False,
                collected_at=now,
                metadata={"attempts": attempts},
            )

        # Ensure metadata includes attempts
        if last_result.metadata is None:
            last_result.metadata = {}
        last_result.metadata["attempts"] = attempts
        return last_result


__all__ = ["StrategyExecutor"]
