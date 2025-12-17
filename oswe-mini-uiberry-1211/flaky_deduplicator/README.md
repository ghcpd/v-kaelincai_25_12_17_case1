# flaky_deduplicator (Fixed)

This is the fixed version of the original "flaky_deduplicator" project. The root cause of the flakiness was returning and iterating over Python sets when generating ordered outputs (strings, hashes). Because set iteration order is undefined and depends on Python's hash randomization (PYTHONHASHSEED), the same input could produce different summaries and report IDs across processes.

What was fixed
- deduplicate_records() now returns a SORTED list of unique IDs (List[str]) rather than a set.
- generate_summary() and create_report() accept sorted lists (List[str]) and produce deterministic outputs.
- Tests exercise single-process and cross-process determinism.

Key principle
- Use a set for deduplication (fast) then convert to a sorted list for any operation that depends on order (string generation, hashing, comparisons):

```py
seen = set(items)
sorted_items = sorted(seen)
output = ", ".join(sorted_items)
```

How to run
- Create a virtualenv and install dev deps:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
```

Files of interest
- src/deduplicator/deduplicator.py  (core deduplication)
- src/deduplicator/reporter.py      (deterministic report generation)
- tests/test_deduplicator.py        (determinism tests, including cross-process check)

License
- Small educational fix for a test case; reuse as needed.