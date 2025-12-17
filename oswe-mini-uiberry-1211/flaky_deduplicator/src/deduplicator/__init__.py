"""Deterministic data deduplication package (fixed).

Top-level symbols are the deterministic (fixed) implementations. Use these
functions in your code and tests to guarantee stable outputs across processes.
"""

from .deduplicator import deduplicate_records, process_csv
from .reporter import generate_summary, create_report

__all__ = ["deduplicate_records", "process_csv", "generate_summary", "create_report"]
