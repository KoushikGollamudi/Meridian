"""Opportunity ingestion package.

Provides normalization, deduplication, storage, and pipeline orchestration
to produce canonical opportunities from collected source data.
"""

from .pipeline import IngestionPipeline

__all__ = ["IngestionPipeline"]
