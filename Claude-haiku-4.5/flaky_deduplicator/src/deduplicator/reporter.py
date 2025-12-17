"""
Report generation for deduplication results.

This module creates human-readable summaries and reports from deduplicated data.
All outputs are deterministic and consistent across runs.
"""

import hashlib
from typing import List, Dict, Any


def generate_summary(unique_ids: List[str]) -> str:
    """
    Generate a summary string from unique IDs.
    
    Args:
        unique_ids: SORTED list of unique record IDs (must be sorted for determinism).
                   The sorting ensures deterministic output regardless of iteration order.
    
    Returns:
        Deterministic summary string with IDs in sorted order.
    
    Examples:
        >>> generate_summary(["1", "2", "3"])
        'Unique IDs: 1, 2, 3'
        >>> generate_summary(["10", "20", "30"])
        'Unique IDs: 10, 20, 30'
    """
    # unique_ids is already sorted, so output is deterministic
    ids_str = ", ".join(str(id_val) for id_val in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary


def create_report(
    records: List[Dict[str, str]], 
    unique_ids: List[str]
) -> Dict[str, Any]:
    """
    Create a comprehensive deduplication report.
    
    Args:
        records: List of unique records (after deduplication)
        unique_ids: SORTED list of unique IDs (must be sorted for determinism).
                   The sorting ensures deterministic report IDs across runs.
    
    Returns:
        Dictionary containing:
        - report_id: Unique report identifier (deterministic hash of summary)
        - summary: Human-readable summary of unique IDs
        - total_unique: Count of unique records
        - records: The list of unique records
    
    Examples:
        >>> records = [{"id": "1", "name": "Alice"}, {"id": "2", "name": "Bob"}]
        >>> unique_ids = ["1", "2"]
        >>> report = create_report(records, unique_ids)
        >>> report["total_unique"]
        2
        >>> report["summary"]
        'Unique IDs: 1, 2'
    """
    summary = generate_summary(unique_ids)
    
    # Now hash is deterministic because summary is deterministic
    # Same input always produces same report_id across different runs
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]
    
    report = {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records
    }
    
    return report
