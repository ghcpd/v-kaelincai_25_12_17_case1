"""Deterministic deduplication logic.

This module provides a deterministic implementation of deduplication:
- Uses a set for fast duplicate detection
- Converts the set of unique IDs to a sorted list so that the
  output order is deterministic (independent of PYTHONHASHSEED)
"""

import csv
from typing import List, Dict, Tuple


def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """Remove duplicate records based on the 'id' field.

    Args:
        records: List of record dictionaries

    Returns:
        Tuple of (unique_records, sorted_unique_ids)
        - unique_records: List of deduplicated records (input order preserved)
        - sorted_unique_ids: SORTED list of unique IDs (deterministic order)
    """
    seen_ids = set()
    unique_records: List[Dict[str, str]] = []

    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)

    # Convert set to sorted list for deterministic output
    sorted_unique_ids = sorted(seen_ids)

    return unique_records, sorted_unique_ids


def process_csv(file_path: str) -> Tuple[List[Dict[str, str]], List[str]]:
    """Read CSV file and deduplicate records.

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
