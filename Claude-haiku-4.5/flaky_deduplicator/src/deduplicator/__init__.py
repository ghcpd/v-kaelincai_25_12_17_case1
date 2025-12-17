"""
Flaky Deduplicator - A data deduplication tool with deterministic output.

This package provides functionality to remove duplicate records from datasets
and generate deterministic reports. All outputs are consistently ordered
to ensure reproducible results across different Python processes.
"""

from .deduplicator import deduplicate_records
from .reporter import generate_summary, create_report

__version__ = "2.0.0"
__all__ = [
    "deduplicate_records",
    "generate_summary",
    "create_report",
]
