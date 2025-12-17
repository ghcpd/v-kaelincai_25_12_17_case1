# Flaky Deduplicator - Fixed Version (v2.0.0)

A robust Python data deduplication tool that reliably removes duplicate records from datasets and generates deterministic reports with consistent output across different Python processes.

## What Was Fixed

**Version 2.0.0 resolves the critical flaky behavior issue from v1.0.0.**

### The Bug (v1.0.0)

The original code used Python sets for output generation, causing **non-deterministic behavior**:

```python
# BROKEN CODE (v1.0.0)
def deduplicate_records(records):
    seen_ids = set()
    # ... deduplication logic ...
    return unique_records, seen_ids  # Returns set!
```

**Problems:**
- Same input data produced **different output strings** across runs
- Report IDs varied due to non-deterministic set iteration order
- Tests were flaky: pass in one process, fail in another
- Root cause: Python's hash randomization (`PYTHONHASHSEED`) changes set iteration order

### The Fix (v2.0.0)

**Convert sets to sorted lists before any operation that depends on order:**

```python
# FIXED CODE (v2.0.0)
def deduplicate_records(records):
    seen_ids = set()
    # ... deduplication logic ...
    sorted_unique_ids = sorted(seen_ids)  # Convert to sorted list
    return unique_records, sorted_unique_ids  # Returns deterministic list
```

**Key Changes:**
1. ✅ Return `List[str]` instead of `Set[str]` from deduplication
2. ✅ Always sort IDs before generating output: `sorted(seen_ids)`
3. ✅ Updated type hints throughout: `Set[str]` → `List[str]`
4. ✅ Added docstrings clarifying ordering requirements
5. ✅ All downstream code expects sorted input

## How It Works

### 1. Deterministic Deduplication

```python
from deduplicator import deduplicate_records, generate_summary, create_report

records = [
    {"id": "3", "name": "Carol"},
    {"id": "1", "name": "Alice"},
    {"id": "2", "name": "Bob"},
    {"id": "1", "name": "Alice"},  # duplicate
]

unique_records, unique_ids = deduplicate_records(records)
# unique_ids = ["1", "2", "3"]  ← Always sorted, consistent across runs
```

### 2. Deterministic Reports

```python
# Same data, run 1
summary1 = generate_summary(unique_ids)  # "Unique IDs: 1, 2, 3"
report1 = create_report(unique_records, unique_ids)

# Same data, run 2
summary2 = generate_summary(unique_ids)  # "Unique IDs: 1, 2, 3" ← Identical!
report2 = create_report(unique_records, unique_ids)

assert summary1 == summary2
assert report1["report_id"] == report2["report_id"]  # ✅ Passes consistently
```

## Key Features

- ✅ **100% Deterministic**: Same input always produces identical output
- ✅ **Cross-Process Consistent**: Works reliably across different Python processes
- ✅ **Sorted Output**: All unique IDs returned in alphabetical/ascending order
- ✅ **Type Safe**: Full type hints indicate ordering guarantees
- ✅ **Well Documented**: Clear docstrings explain ordering requirements
- ✅ **Thoroughly Tested**: Comprehensive test suite including cross-process tests

## Installation

### Prerequisites
- Python 3.7 or higher
- pip

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Navigate to source directory
cd src
```

## Usage

### Basic Example

```python
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from deduplicator import deduplicate_records, generate_summary, create_report

# Sample data
records = [
    {"id": "U001", "name": "Alice Smith"},
    {"id": "U002", "name": "Bob Jones"},
    {"id": "U001", "name": "Alice Smith"},  # duplicate
    {"id": "U003", "name": "Carol White"},
]

# Deduplicate
unique_records, unique_ids = deduplicate_records(records)

print(f"Total records: {len(records)}")
print(f"Unique records: {len(unique_records)}")
print(f"Unique IDs: {unique_ids}")  # ['U001', 'U002', 'U003']

# Generate summary
summary = generate_summary(unique_ids)
print(f"\n{summary}")  # Unique IDs: U001, U002, U003

# Create full report
report = create_report(unique_records, unique_ids)
print(f"\nReport ID: {report['report_id']}")
print(f"Summary: {report['summary']}")
print(f"Total Unique: {report['total_unique']}")
```

### Reading from CSV

```python
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from deduplicator import deduplicate_records, create_report

# Read CSV file
def read_csv(filename):
    records = []
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)
    return records

# Process
records = read_csv("data/sample_data.csv")
unique_records, unique_ids = deduplicate_records(records)
report = create_report(unique_records, unique_ids)

print(f"Processed {len(records)} records")
print(f"Found {report['total_unique']} unique records")
print(report['summary'])
print(f"Report ID: {report['report_id']}")
```

## Running Tests

### All Tests (Recommended)
```bash
# From project root
pytest tests/ -v
```

### Verify Determinism
```bash
# Run tests multiple times - should pass every time
for i in {1..20}; do
    echo "Test run $i"
    pytest tests/ -q
    if [ $? -ne 0 ]; then
        echo "FAILED at run $i"
        exit 1
    fi
done
echo "All 20 test runs passed!"
```

### Cross-Process Test
```bash
# Verify consistency across different Python processes
for i in {1..10}; do
    python -c "import sys; sys.path.insert(0, 'src'); from deduplicator import deduplicate_records, generate_summary; records = [{'id': 'C'}, {'id': 'A'}, {'id': 'B'}]; u_records, u_ids = deduplicate_records(records); print(generate_summary(u_ids))"
done
```

All outputs should be identical: `Unique IDs: A, B, C`

## Project Structure

```
flaky_deduplicator/
├── README.md                    # This file
├── requirements.txt             # Project dependencies
├── pytest.ini                   # pytest configuration
├── KNOWN_ISSUE.md              # Documentation of original bug
├── data/
│   └── sample_data.csv         # Sample CSV data for testing
├── src/
│   └── deduplicator/
│       ├── __init__.py         # Package initialization
│       ├── deduplicator.py     # Core deduplication logic (FIXED)
│       └── reporter.py         # Report generation (FIXED)
└── tests/
    └── test_deduplicator.py    # Comprehensive test suite
```

## API Reference

### `deduplicate_records(records)`

Removes duplicate records based on the 'id' field.

**Parameters:**
- `records` (List[Dict[str, str]]): List of record dictionaries

**Returns:**
- Tuple[List[Dict[str, str]], List[str]]: 
  - unique_records: Deduplicated records (order preserved)
  - sorted_unique_ids: **Sorted** unique IDs (deterministic order)

**Example:**
```python
records = [{"id": "1", "name": "A"}, {"id": "2", "name": "B"}, {"id": "1", "name": "A"}]
unique, ids = deduplicate_records(records)
# unique = [{"id": "1", "name": "A"}, {"id": "2", "name": "B"}]
# ids = ["1", "2"]
```

### `generate_summary(unique_ids)`

Creates a summary string from unique IDs.

**Parameters:**
- `unique_ids` (List[str]): **Must be sorted** list of unique IDs

**Returns:**
- str: Summary string like "Unique IDs: 1, 2, 3"

**Example:**
```python
summary = generate_summary(["1", "2", "3"])
# "Unique IDs: 1, 2, 3"
```

### `create_report(records, unique_ids)`

Creates a comprehensive deduplication report.

**Parameters:**
- `records` (List[Dict[str, str]]): Deduplicated records
- `unique_ids` (List[str]): **Must be sorted** unique IDs

**Returns:**
- Dict[str, Any]: Report with keys:
  - `report_id`: Deterministic hash-based ID (RPT-xxxxxxxx)
  - `summary`: Summary string
  - `total_unique`: Count of unique records
  - `records`: The unique records list

**Example:**
```python
report = create_report([{"id": "1"}], ["1"])
# {
#     "report_id": "RPT-a1b2c3d4",
#     "summary": "Unique IDs: 1",
#     "total_unique": 1,
#     "records": [{"id": "1"}]
# }
```

## Version History

### v2.0.0 (Current)
- ✅ **FIXED**: Replaced sets with sorted lists for deterministic output
- ✅ **FIXED**: All functions now return/accept `List[str]` instead of `Set[str]`
- ✅ **ADDED**: Cross-process consistency tests
- ✅ **ADDED**: Comprehensive documentation of the fix
- ✅ **IMPROVED**: Type hints now accurately reflect ordering guarantees

### v1.0.0 (Original - Flaky)
- ❌ Used Python sets for output
- ❌ Non-deterministic behavior across runs
- ❌ Flaky tests

## Why This Matters

### The Problem with Sets

Python's set iteration order is **intentionally randomized** for security:
- Each process gets a different `PYTHONHASHSEED`
- Same set → different iteration order → different outputs
- This is by design (prevents hash collision attacks)

### The Solution

**Always sort collections before generating output:**

```python
# WRONG: Don't iterate over sets directly
ids_str = ", ".join(set_of_ids)  # ❌ Non-deterministic

# RIGHT: Sort before using in output
ids_str = ", ".join(sorted(set_of_ids))  # ✅ Deterministic
```

### When This Matters

- ✅ CI/CD pipelines (different processes may fail)
- ✅ Report generation (same data must produce same report ID)
- ✅ Testing (tests shouldn't be flaky)
- ✅ Reproducibility (ability to reproduce results)

## Troubleshooting

### Tests Fail Intermittently
**This shouldn't happen!** All flakiness has been fixed.
- If you see intermittent failures, verify:
  1. Python version >= 3.7
  2. Latest version of dependencies: `pip install -r requirements.txt`
  3. No custom `PYTHONHASHSEED` set

### Different Output Across Runs
**This shouldn't happen!** All outputs are now deterministic.
- Verify you're using the fixed version (v2.0.0)
- Check that all IDs are being sorted correctly
- Run the verification script: `python verify_fix.py`

## Contributing

When modifying the code:
- Always sort sets before generating output
- Use `List[str]` for sorted collections, `Set[str]` for intermediate work
- Add type hints that reflect ordering: `unique_ids: List[str]`
- Include docstrings explaining ordering requirements
- Add cross-process tests for any new functions

## License

This project is provided as-is for educational purposes.

## References

- [Python: Hash Randomization](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONHASHSEED)
- [Python: Set Objects](https://docs.python.org/3/tutorial/datastructures.html#sets)
- [Python: sorted() Function](https://docs.python.org/3/library/functions.html#sorted)
