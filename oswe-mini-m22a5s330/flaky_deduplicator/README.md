# Deterministic Data Deduplicator - Fixed Version

## Overview

This project contains a fixed version of the data deduplication tool. The previous implementation returned sets of IDs which caused non-deterministic output order across Python processes. The fix converts sets to sorted lists before generating output, ensuring deterministic summaries and report IDs across runs and processes.

## What Was Fixed

- deduplicate_records() now returns a sorted List[str] of unique IDs instead of a set
- generate_summary() and create_report() accept sorted lists and therefore produce deterministic output
- Tests include cross-process checks to verify deterministic behavior

See the tests in `tests/test_deduplicator.py` for verification examples.
