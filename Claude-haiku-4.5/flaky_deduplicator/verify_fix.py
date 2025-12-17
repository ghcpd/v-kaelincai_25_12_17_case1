"""
Verification script to demonstrate that the fix makes output deterministic.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from deduplicator import deduplicate_records, generate_summary, create_report


def verify_determinism():
    """Verify that the fix makes output deterministic."""
    
    records = [
        {"id": "Z9", "name": "Zoe"},
        {"id": "A1", "name": "Alice"},
        {"id": "M5", "name": "Mike"},
        {"id": "A1", "name": "Alice"},  # duplicate
    ]
    
    print("Running deduplication 10 times...")
    print("-" * 80)
    summaries = []
    report_ids = []
    
    for i in range(10):
        unique_records, unique_ids = deduplicate_records(records)
        summary = generate_summary(unique_ids)
        report = create_report(unique_records, unique_ids)
        
        summaries.append(summary)
        report_ids.append(report["report_id"])
        
        print(f"Run {i+1:2d}: {summary} | Report ID: {report['report_id']}")
    
    print("-" * 80)
    
    # Verify all are identical
    unique_summaries = set(summaries)
    unique_report_ids = set(report_ids)
    
    if len(unique_summaries) == 1 and len(unique_report_ids) == 1:
        print("\n✅ SUCCESS: All outputs are deterministic!")
        print(f"   Summary: {summaries[0]}")
        print(f"   Report ID: {report_ids[0]}")
        print(f"   Unique IDs: {sorted(['Z9', 'A1', 'M5'])}")
        return True
    else:
        print("\n❌ FAILURE: Outputs vary across runs!")
        print(f"   Unique summaries: {unique_summaries}")
        print(f"   Unique report IDs: {unique_report_ids}")
        return False


if __name__ == "__main__":
    success = verify_determinism()
    sys.exit(0 if success else 1)
