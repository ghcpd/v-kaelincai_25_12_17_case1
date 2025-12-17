"""Data deduplication logic with deterministic output."""

import csv
from typing import List, Dict, Tuple


def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Remove duplicate records based on 'id' field.
    
    Returns unique_records and a SORTED list of unique IDs for deterministic output.
    """
    seen_ids = set()
    unique_records = []
    
    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)
    
    sorted_unique_ids = sorted(seen_ids)
    return unique_records, sorted_unique_ids


def process_csv(file_path: str) -> Tuple[List[Dict[str, str]], List[str]]:
    records = []
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)
    return deduplicate_records(records)
