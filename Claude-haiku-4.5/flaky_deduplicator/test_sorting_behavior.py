"""Test sorted output behavior"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from deduplicator import deduplicate_records, generate_summary


def test_sorting():
    print("=== TESTING SORTED OUTPUT BEHAVIOR ===\n")
    
    test_cases = [
        ([{"id": "Z"}, {"id": "A"}, {"id": "M"}, {"id": "A"}], "Letters"),
        ([{"id": "100"}, {"id": "20"}, {"id": "3"}], "Numbers as strings"),
        ([{"id": "z"}, {"id": "A"}, {"id": "a"}], "Mixed case (ASCII order)"),
        ([{"id": "zebra"}, {"id": "apple"}, {"id": "monkey"}], "Words"),
        ([{"id": "999"}, {"id": "10"}, {"id": "2"}], "Numeric strings (string sort)")
    ]
    
    for records, desc in test_cases:
        unique_records, unique_ids = deduplicate_records(records)
        summary = generate_summary(unique_ids)
        print(f"{desc}:")
        print(f"  Input:    {[r['id'] for r in records]}")
        print(f"  Output:   {unique_ids}")
        print(f"  Summary:  {summary}")
        print()


if __name__ == "__main__":
    test_sorting()
