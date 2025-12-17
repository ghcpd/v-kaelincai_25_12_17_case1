from typing import List, Dict, Tuple


def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Remove duplicate records based on 'id' field.

    Args:
        records: List of record dictionaries

    Returns:
        Tuple of (unique_records, sorted_unique_ids)
        - unique_records: List of deduplicated records (order preserved from input)
        - sorted_unique_ids: SORTED list of unique IDs (deterministic order)
    """
    seen_ids = set()
    unique_records = []

    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)

    # FIX: Convert set to sorted list for deterministic output
    sorted_unique_ids = sorted(seen_ids)

    return unique_records, sorted_unique_ids