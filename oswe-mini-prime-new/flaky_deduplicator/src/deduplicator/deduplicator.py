from typing import List, Dict, Tuple


def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """Remove duplicate records based on the 'id' field.

    Args:
        records: List of record dictionaries.

    Returns:
        Tuple of (unique_records, sorted_unique_ids)
        - unique_records: List of deduplicated records (input order preserved)
        - sorted_unique_ids: SORTED list of unique IDs (deterministic)
    """
    seen_ids = set()
    unique_records: List[Dict[str, str]] = []

    for record in records:
        record_id = str(record.get("id", ""))
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)

    # FIX: Return a deterministic, sorted list of unique IDs
    sorted_unique_ids = sorted(seen_ids)

    return unique_records, sorted_unique_ids
