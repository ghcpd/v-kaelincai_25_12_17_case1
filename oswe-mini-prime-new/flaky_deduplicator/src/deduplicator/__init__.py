"""Deduplicator package interface."""
from .deduplicator import deduplicate_records
from .reporter import generate_summary, create_report

__all__ = ["deduplicate_records", "generate_summary", "create_report"]
