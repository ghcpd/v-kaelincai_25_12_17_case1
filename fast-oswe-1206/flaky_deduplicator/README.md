# Flaky Deduplicator (Fixed Version)

This project demonstrates a deterministic, fixed version of a data deduplication tool.

## What was fixed?

The original implementation returned `set` objects for unique IDs and iterated
over them to generate summary strings and report IDs. A `set` has undefined
iteration order (depends on `PYTHONHASHSEED`), causing non-deterministic and
flaky outputs across runs and processes.

**Fix:** The implementation now returns a **sorted list** of unique IDs and
uses that list for all downstream operations. Sorting ensures deterministic
output and consistent report IDs.

## Project layout

```
flaky_deduplicator/
├── README.md
├── requirements.txt
├── pytest.ini
├── data/
│   └── sample_data.csv
├── src/
│   └── deduplicator/
│       ├── __init__.py
│       ├── deduplicator.py
│       └── reporter.py
└── tests/
    └── test_deduplicator.py
```

## Usage

```py
from deduplicator import deduplicate_records, generate_summary, create_report

records = [
    {"id": "1", "name": "Alice"},
    {"id": "2", "name": "Bob"},
    {"id": "1", "name": "Alice"},  # duplicate
    {"id": "3", "name": "Carol"},
]

unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
report = create_report(unique_records, unique_ids)

print(summary)  # Unique IDs: 1, 2, 3
print(report)
```

All outputs are deterministic and the report ID will be identical across
processes for the same input data.

## Tests

Run the tests with:

```powershell
pip install -r requirements.txt
pytest -v
```

The tests are designed to pass 100% of the time; see `tests/test_deduplicator.py` for the test cases.
