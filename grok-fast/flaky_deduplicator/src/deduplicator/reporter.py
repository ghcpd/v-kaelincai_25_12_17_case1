import hashlib
from typing import List, Dict, Any


def generate_summary(unique_ids: List[str]) -> str:
    """
    Generate a summary string from unique IDs.

    Args:
        unique_ids: SORTED list of unique record IDs (must be sorted for determinism)

    Returns:
        Deterministic summary string
    """
    # unique_ids is already sorted, so output is deterministic
    ids_str = ", ".join(str(id) for id in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary


def create_report(records: List[Dict[str, str]], unique_ids: List[str]) -> Dict[str, Any]:
    """
    Create a deduplication report.

    Args:
        records: List of unique records
        unique_ids: SORTED list of unique IDs (must be sorted for determinism)

    Returns:
        Deterministic report dictionary with summary, count, and hash
    """
    summary = generate_summary(unique_ids)

    # Now hash is deterministic because summary is deterministic
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]

    report = {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records
    }

    return report