# Flaky Deduplicator - Fixed Version

A Python data cleaning tool that removes duplicate records from CSV files and generates deduplication reports with **deterministic output**.

## What Was Fixed

This is the **fixed version** of the deduplicator project. The original version had a critical flaky behavior issue where the same input data would produce different output strings and report IDs across different runs due to Python's hash randomization.

### The Problem
- Functions returned Python `sets` with undefined iteration order
- Code iterated over sets to generate output strings
- Set iteration order depends on `PYTHONHASHSEED` (varies across processes)
- Same set → different iteration orders → different outputs
- Report IDs (based on summary hashes) also varied

### The Solution
- **Convert sets to sorted lists** before any operation that depends on order
- Return `sorted(seen_ids)` instead of `seen_ids` in `deduplicate_records()`
- Update all downstream code to accept and expect sorted lists
- All outputs are now deterministic and consistent across processes

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from deduplicator import deduplicate_records, generate_summary, create_report

# Sample data
records = [
    {"id": "Z9", "name": "Zoe"},
    {"id": "A1", "name": "Alice"},
    {"id": "M5", "name": "Mike"},
    {"id": "A1", "name": "Alice"},  # duplicate
]

# Deduplicate
unique_records, unique_ids = deduplicate_records(records)
# unique_ids is now ['A1', 'M5', 'Z9'] (sorted!)

# Generate summary
summary = generate_summary(unique_ids)
# Always: "Unique IDs: A1, M5, Z9"

# Create report
report = create_report(unique_records, unique_ids)
# report_id is now deterministic: always the same for same input
```

## Key Features

- ✅ **Deterministic output**: Same input always produces same output
- ✅ **Sorted results**: Unique IDs are returned in sorted order
- ✅ **Cross-process consistency**: Works the same across different Python processes
- ✅ **Type-safe**: Proper type hints with `List[str]` instead of `Set[str]`
- ✅ **Well-documented**: Clear docstrings explaining ordering requirements

## Testing

Run the tests to verify the fix:

```bash
pytest tests/ -v
```

For thorough verification, run tests multiple times:

```bash
# Run tests 20 times - should pass every time
for i in {1..20}; do
    echo "Test run $i"
    pytest tests/ -v
    if [ $? -ne 0 ]; then
        echo "FAILED at run $i"
        exit 1
    fi
done
echo "All 20 test runs passed!"
```

## Project Structure

```
flaky_deduplicator/
├── README.md                    # This file
├── requirements.txt             # Dependencies (pytest only)
├── pytest.ini                   # pytest configuration
├── data/
│   └── sample_data.csv         # Sample CSV data
├── src/
│   └── deduplicator/
│       ├── __init__.py
│       ├── deduplicator.py     # Core deduplication logic
│       └── reporter.py         # Report generation
└── tests/
    └── test_deduplicator.py    # Test cases
```

## API Reference

### `deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]`

Removes duplicate records based on the 'id' field.

**Returns**: `(unique_records, sorted_unique_ids)`
- `unique_records`: Records with duplicates removed (order preserved from input)
- `sorted_unique_ids`: **Sorted** list of unique IDs (deterministic order)

### `generate_summary(unique_ids: List[str]) -> str`

Generates a summary string from sorted unique IDs.

**Note**: `unique_ids` must be sorted for deterministic output.

### `create_report(records: List[Dict[str, str]], unique_ids: List[str]) -> Dict[str, Any]`

Creates a complete deduplication report with deterministic report ID.

**Note**: `unique_ids` must be sorted for deterministic report ID.

## Verification

Run the included verification script:

```python
# verify_fix.py
from deduplicator import deduplicate_records, generate_summary, create_report

def verify_determinism():
    records = [
        {"id": "Z9", "name": "Zoe"},
        {"id": "A1", "name": "Alice"},
        {"id": "M5", "name": "Mike"},
        {"id": "A1", "name": "Alice"},  # duplicate
    ]
    
    print("Running deduplication 10 times...")
    summaries = []
    report_ids = []
    
    for i in range(10):
        unique_records, unique_ids = deduplicate_records(records)
        summary = generate_summary(unique_ids)
        report = create_report(unique_records, unique_ids)
        
        summaries.append(summary)
        report_ids.append(report["report_id"])
        
        print(f"Run {i+1}: {summary} | Report ID: {report['report_id']}")
    
    # Verify all are identical
    if len(set(summaries)) == 1 and len(set(report_ids)) == 1:
        print("\n✅ SUCCESS: All outputs are deterministic!")
        print(f"   Summary: {summaries[0]}")
        print(f"   Report ID: {report_ids[0]}")
        return True
    else:
        print("\n❌ FAILURE: Outputs vary across runs!")
        return False

if __name__ == "__main__":
    import sys
    sys.exit(0 if verify_determinism() else 1)
```

## Important Principles

1. **Set iteration order is undefined**: Never assume sets iterate in any particular order
2. **Always sort for output**: Use `sorted(set(...))` when order matters
3. **Test across processes**: Bugs may hide in single-process tests
4. **Document ordering requirements**: Make it clear when inputs must be sorted

## License

This project is provided as-is for educational purposes.