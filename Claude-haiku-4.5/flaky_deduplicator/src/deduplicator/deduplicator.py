"""
Core deduplication logic for removing duplicate records.

This module provides functionality to deduplicate records based on their ID field.
All outputs are deterministically sorted to ensure consistent behavior across
different Python processes and runs.
"""

from typing import List, Dict, Tuple


def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Remove duplicate records based on 'id' field.
    
    This function maintains the order of first occurrence for records while
    returning unique IDs in a deterministically sorted order.
    
    Args:
        records: List of record dictionaries. Each record should have an 'id' field.
    
    Returns:
        Tuple of (unique_records, sorted_unique_ids)
        - unique_records: List of deduplicated records (order preserved from input)
        - sorted_unique_ids: SORTED list of unique IDs in ascending order (deterministic)
    
    Examples:
        >>> records = [
        ...     {"id": "1", "name": "Alice"},
        ...     {"id": "2", "name": "Bob"},
        ...     {"id": "1", "name": "Alice"},  # duplicate
        ...     {"id": "3", "name": "Carol"}
        ... ]
        >>> unique_records, unique_ids = deduplicate_records(records)
        >>> len(unique_records)
        3
        >>> unique_ids
        ['1', '2', '3']
    """
    seen_ids = set()
    unique_records = []
    
    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)
    
    # FIX: Convert set to sorted list for deterministic output
    # This ensures consistent ordering across different Python processes
    # and different runs with different PYTHONHASHSEED values
    sorted_unique_ids = sorted(seen_ids)
    
    return unique_records, sorted_unique_ids
