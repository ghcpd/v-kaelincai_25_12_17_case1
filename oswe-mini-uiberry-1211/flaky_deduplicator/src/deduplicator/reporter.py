"""Deterministic report generation.

This module expects a SORTED list of unique IDs (List[str]) whenever an
operation depends on ordering (string generation, hashing). That guarantees
that summaries and report IDs remain stable across different Python processes.
"""

from typing import List, Dict, Any
import hashlib


def generate_summary(unique_ids: List[str]) -> str:
    """
    Generate a deterministic summary string from a sorted list of unique IDs.

    Args:
        unique_ids: Sorted list of unique record IDs (must be sorted for determinism)

    Returns:
        Deterministic summary string
    """
    # unique_ids is sorted by the deduplicator; join will be deterministic
    ids_str = ", ".join(str(i) for i in unique_ids)
    return f"Unique IDs: {ids_str}"


def create_report(records: List[Dict[str, str]], unique_ids: List[str]) -> Dict[str, Any]:
    """
    Create a deterministic deduplication report.

    Args:
        records: List of unique records
        unique_ids: Sorted list of unique IDs (deterministic)

    Returns:
        Deterministic report dictionary with summary, count, and hash
    """
    summary = generate_summary(unique_ids)
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]

    return {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records,
    }
