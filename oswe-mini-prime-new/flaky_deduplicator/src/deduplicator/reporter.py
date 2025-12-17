import hashlib
from typing import List, Dict, Any


def generate_summary(unique_ids: List[str]) -> str:
    """Generate a deterministic summary string from a sorted list of unique IDs.

    Args:
        unique_ids: SORTED list of unique record IDs (deterministic order required)

    Returns:
        Deterministic summary string.
    """
    ids_str = ", ".join(str(i) for i in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary


def create_report(records: List[Dict[str, Any]], unique_ids: List[str]) -> Dict[str, Any]:
    """Create a deduplication report in a deterministic way.

    Args:
        records: List of unique records
        unique_ids: SORTED list of unique IDs

    Returns:
        Report dict with deterministic summary and report_id
    """
    summary = generate_summary(unique_ids)
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]

    report = {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records,
    }

    return report
