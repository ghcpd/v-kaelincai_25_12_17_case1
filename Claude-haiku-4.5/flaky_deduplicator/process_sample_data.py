"""
Sample data processing and validation script
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from deduplicator import deduplicate_records, generate_summary, create_report


def process_csv_file(csv_path):
    """Process CSV file and generate report"""
    print(f"\nProcessing CSV file: {csv_path}")
    print("-" * 70)
    
    # Read CSV
    records = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)
    
    print(f"Total records in CSV: {len(records)}")
    print(f"Fields: {list(records[0].keys()) if records else 'N/A'}")
    print()
    
    # Show raw data
    print("Raw data:")
    for i, record in enumerate(records):
        print(f"  {i+1}. ID={record['id']}, Name={record['name']}, Email={record['email']}")
    
    print()
    
    # Deduplicate
    unique_records, unique_ids = deduplicate_records(records)
    
    print(f"Unique records: {len(unique_records)}")
    print(f"Duplicates removed: {len(records) - len(unique_records)}")
    print(f"Unique IDs: {unique_ids}")
    print()
    
    # Generate summary
    summary = generate_summary(unique_ids)
    print(f"Summary: {summary}")
    print()
    
    # Create full report
    report = create_report(unique_records, unique_ids)
    print("Report:")
    print(f"  Report ID: {report['report_id']}")
    print(f"  Total Unique: {report['total_unique']}")
    print(f"  Summary: {report['summary']}")
    print()
    
    # Show deduplicated data
    print("Deduplicated data:")
    for i, record in enumerate(unique_records):
        print(f"  {i+1}. ID={record['id']}, Name={record['name']}, Email={record['email']}, Age={record['age']}")
    
    return report


def test_consistency(csv_path, runs=5):
    """Test that processing the same file produces consistent results"""
    print(f"\n\nTesting consistency across {runs} runs...")
    print("-" * 70)
    
    reports = []
    for run in range(runs):
        # Read CSV fresh each time
        records = []
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(row)
        
        unique_records, unique_ids = deduplicate_records(records)
        report = create_report(unique_records, unique_ids)
        reports.append(report)
    
    # Check consistency
    report_ids = [r['report_id'] for r in reports]
    summaries = [r['summary'] for r in reports]
    
    all_same_id = len(set(report_ids)) == 1
    all_same_summary = len(set(summaries)) == 1
    
    print(f"Report IDs: {set(report_ids)}")
    print(f"Summaries: {set(summaries)}")
    print()
    
    if all_same_id and all_same_summary:
        print(f"✅ PASS: All {runs} runs produced identical results")
        return True
    else:
        print(f"❌ FAIL: Results varied across runs")
        return False


if __name__ == "__main__":
    csv_file = Path(__file__).parent / "data" / "sample_data.csv"
    
    print("="*70)
    print("SAMPLE DATA PROCESSING VALIDATION")
    print("="*70)
    
    if csv_file.exists():
        # Process the file
        report = process_csv_file(str(csv_file))
        
        # Test consistency
        consistency_pass = test_consistency(str(csv_file), runs=5)
        
        print("\n" + "="*70)
        if consistency_pass:
            print("✅ ALL SAMPLE DATA VALIDATION TESTS PASSED")
        else:
            print("❌ SOME VALIDATION TESTS FAILED")
        print("="*70 + "\n")
    else:
        print(f"❌ CSV file not found: {csv_file}")
