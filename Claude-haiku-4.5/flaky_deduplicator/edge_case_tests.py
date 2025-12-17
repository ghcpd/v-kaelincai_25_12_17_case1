"""
Edge case testing script to validate all functionality
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from deduplicator import deduplicate_records, generate_summary, create_report


def test_edge_case_1():
    """Test with numeric string IDs"""
    print("\n1. Testing with numeric string IDs (string sort vs numeric sort)...")
    print("-" * 70)
    records = [
        {"id": "999", "name": "Very High"},
        {"id": "1", "name": "One"},
        {"id": "100", "name": "Hundred"},
        {"id": "10", "name": "Ten"},
        {"id": "1", "name": "One Duplicate"}
    ]
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    
    print(f"Input IDs: 999, 1, 100, 10, 1 (last is duplicate)")
    print(f"Sorted Output IDs: {unique_ids}")
    print(f"Summary: {summary}")
    print(f"Note: Sorted as strings, not numbers (1 < 10 < 100 < 999)")
    print(f"✅ PASS: {len(unique_ids)} == 4 unique records" if len(unique_ids) == 4 else "❌ FAIL")


def test_edge_case_2():
    """Test with empty strings and special characters"""
    print("\n2. Testing with empty strings and special characters...")
    print("-" * 70)
    records = [
        {"id": "", "name": "Empty ID 1"},
        {"id": "A-1", "name": "With dash"},
        {"id": "B_2", "name": "With underscore"},
        {"id": "", "name": "Empty ID 2 (duplicate)"},
        {"id": "A-1", "name": "With dash (duplicate)"}
    ]
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    
    print(f"Input IDs: empty, A-1, B_2, empty (dup), A-1 (dup)")
    print(f"Output IDs: {unique_ids}")
    print(f"Summary: {summary}")
    print(f"✅ PASS: {len(unique_ids)} == 3 unique records" if len(unique_ids) == 3 else "❌ FAIL")


def test_edge_case_3():
    """Test with single record"""
    print("\n3. Testing with single record...")
    print("-" * 70)
    records = [{"id": "SINGLE", "name": "Only One"}]
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    report = create_report(unique_records, unique_ids)
    
    print(f"Input: 1 record")
    print(f"Output IDs: {unique_ids}")
    print(f"Summary: {summary}")
    print(f"Report ID: {report['report_id']}")
    print(f"✅ PASS: Handled single record" if len(unique_ids) == 1 else "❌ FAIL")


def test_edge_case_4():
    """Test with all duplicates"""
    print("\n4. Testing with all duplicate records...")
    print("-" * 70)
    records = [
        {"id": "SAME", "name": "Record 1"},
        {"id": "SAME", "name": "Record 2"},
        {"id": "SAME", "name": "Record 3"},
        {"id": "SAME", "name": "Record 4"}
    ]
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    
    print(f"Input: 4 records all with same ID 'SAME'")
    print(f"Output IDs: {unique_ids}")
    print(f"Output Records: {len(unique_records)}")
    print(f"Summary: {summary}")
    print(f"✅ PASS: {len(unique_ids)} == 1 unique record" if len(unique_ids) == 1 else "❌ FAIL")


def test_edge_case_5():
    """Test with empty list"""
    print("\n5. Testing with empty list...")
    print("-" * 70)
    records = []
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    
    print(f"Input: Empty list")
    print(f"Output IDs: {unique_ids}")
    print(f"Summary: {summary}")
    print(f"✅ PASS: Handled empty list" if len(unique_ids) == 0 else "❌ FAIL")


def test_edge_case_6():
    """Test with mixed case IDs"""
    print("\n6. Testing with mixed case IDs (case-sensitive sorting)...")
    print("-" * 70)
    records = [
        {"id": "zebra", "name": "Lowercase Z"},
        {"id": "Apple", "name": "Uppercase A"},
        {"id": "MONKEY", "name": "Uppercase M"},
        {"id": "apple", "name": "Lowercase A (different from Apple)"}
    ]
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    
    print(f"Input IDs: zebra, Apple, MONKEY, apple")
    print(f"Output IDs (sorted): {unique_ids}")
    print(f"Summary: {summary}")
    print(f"Note: Uppercase comes before lowercase in ASCII sort")
    print(f"✅ PASS: {len(unique_ids)} == 4 unique records" if len(unique_ids) == 4 else "❌ FAIL")


def test_edge_case_7():
    """Test determinism with complex data"""
    print("\n7. Testing determinism with complex dataset (5 runs)...")
    print("-" * 70)
    records = [
        {"id": "Z", "name": "Zoe", "age": 30},
        {"id": "A", "name": "Alice", "age": 25},
        {"id": "M", "name": "Mike", "age": 35},
        {"id": "B", "name": "Bob", "age": 28},
        {"id": "A", "name": "Alice", "age": 25}  # duplicate
    ]
    
    results = []
    for run in range(5):
        unique_records, unique_ids = deduplicate_records(records)
        summary = generate_summary(unique_ids)
        results.append(summary)
    
    all_same = len(set(results)) == 1
    print(f"Run outputs: {results[0]}")
    print(f"All runs identical: {all_same}")
    print(f"✅ PASS: Deterministic across 5 runs" if all_same else "❌ FAIL: Outputs vary")


def test_edge_case_8():
    """Test with very large ID values"""
    print("\n8. Testing with large ID values...")
    print("-" * 70)
    records = [
        {"id": "999999999999", "name": "Very Large"},
        {"id": "000000000001", "name": "Leading Zeros"},
        {"id": "999999999999", "name": "Very Large (duplicate)"}
    ]
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    
    print(f"Input IDs: 999999999999, 000000000001, 999999999999 (dup)")
    print(f"Output IDs: {unique_ids}")
    print(f"Summary: {summary}")
    print(f"✅ PASS: {len(unique_ids)} == 2 unique records" if len(unique_ids) == 2 else "❌ FAIL")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("EDGE CASE VALIDATION TEST SUITE")
    print("="*70)
    
    test_edge_case_1()
    test_edge_case_2()
    test_edge_case_3()
    test_edge_case_4()
    test_edge_case_5()
    test_edge_case_6()
    test_edge_case_7()
    test_edge_case_8()
    
    print("\n" + "="*70)
    print("✅ ALL EDGE CASE TESTS COMPLETED")
    print("="*70 + "\n")
