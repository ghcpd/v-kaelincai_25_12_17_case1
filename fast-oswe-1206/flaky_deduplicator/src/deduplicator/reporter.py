"""Deterministic report generation.

This module provides functions that generate deterministic summary strings
and report dictionaries by using sorted lists (not sets) for unique IDs.
"""

from typing import List, Dict
import hashlib


def generate_summary(unique_ids: List[str]) -> str:
    """Generate a deterministic summary string from a sorted list of unique IDs.

    Args:
        unique_ids: Sorted list of unique record IDs (must be sorted by caller)

    Returns:
        Deterministic summary string
    """
    # unique_ids is expected to be sorted, so join produces deterministic output
    ids_str = ", ".join(str(id) for id in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary


def create_report(records: List[Dict[str, str]], unique_ids: List[str]) -> Dict[str, any]:
    """Create a deterministic deduplication report.

    Args:
        records: List of unique records
        unique_ids: Sorted list of unique IDs (must be sorted by caller)

    Returns:
        Report dictionary with deterministic summary and report_id
    """
    summary = generate_summary(unique_ids)

    # Hash based on deterministic summary
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]

    report = {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records,
    }

    return report
