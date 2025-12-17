"""Report generation with deterministic behavior."""

from typing import List, Dict
import hashlib


def generate_summary(unique_ids: List[str]) -> str:
    """Generate a deterministic summary from a sorted list of unique IDs."""
    ids_str = ", ".join(str(id) for id in unique_ids)
    return f"Unique IDs: {ids_str}"


def create_report(records: List[Dict[str, str]], unique_ids: List[str]) -> Dict[str, any]:
    summary = generate_summary(unique_ids)
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]
    return {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records
    }
