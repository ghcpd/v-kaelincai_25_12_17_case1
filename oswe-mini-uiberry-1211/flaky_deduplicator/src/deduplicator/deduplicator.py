"""Deterministic deduplication logic.

This module implements the fix: when order matters we return a sorted list
of unique IDs instead of a set. Consumers should treat the returned
unique_ids as ordered (sorted) and rely on that for deterministic outputs.
"""

import csv
from typing import List, Dict, Tuple


def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Remove duplicate records based on the 'id' field and return a SORTED
    list of unique IDs to guarantee deterministic ordering across runs.

    Args:
        records: List of record dictionaries

    Returns:
        Tuple of (unique_records, sorted_unique_ids)
        - unique_records: List of deduplicated records (order preserved from input)
        - sorted_unique_ids: SORTED list of unique IDs (deterministic order)
    """
    seen_ids = set()
    unique_records: List[Dict[str, str]] = []

    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)

    # FIX: Convert set to sorted list for deterministic output
    sorted_unique_ids: List[str] = sorted(seen_ids)

    return unique_records, sorted_unique_ids


def process_csv(file_path: str) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Read CSV file and deduplicate records. Returns deterministic sorted IDs.

    Args:
        file_path: Path to CSV file

    Returns:
        Tuple of (unique_records, sorted_unique_ids)
    """
    records: List[Dict[str, str]] = []

    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)

    return deduplicate_records(records)
