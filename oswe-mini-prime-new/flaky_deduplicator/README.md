# Flaky Deduplicator (Fixed)

This is a fixed version of the data deduplication utility that previously produced non-deterministic outputs due to iterating over `set` objects.

Key points:

- The deduplicator now returns a sorted list of unique IDs (instead of a `set`) to ensure deterministic ordering across processes.
- Summary generation and report hashing are deterministic because they rely on the sorted list of IDs.
- Tests include cross-process verification to guarantee determinism even across separate Python processes.

What was fixed

- Converted `seen_ids` (set) into a `sorted` list before returning from `deduplicate_records()`.
- Updated `generate_summary()` and `create_report()` to accept a `List[str]` (sorted) instead of `Set[str]`.
- Added type hints and docstrings clarifying ordering requirements.

How to run tests

Install dev deps:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
pytest tests -q
```

Manual verification script: `verify_fix.py` (included) will run local checks to confirm determinism.
