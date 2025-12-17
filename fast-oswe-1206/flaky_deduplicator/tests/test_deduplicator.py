"""Tests for deterministic deduplication and reporting."""

from deduplicator import deduplicate_records, generate_summary, create_report
import subprocess


def test_basic_deduplication():
    records = [
        {"id": "1", "name": "Alice"},
        {"id": "2", "name": "Bob"},
        {"id": "1", "name": "Alice"},  # duplicate
        {"id": "3", "name": "Carol"},
    ]

    unique_records, unique_ids = deduplicate_records(records)

    assert len(unique_records) == 3
    assert len(unique_ids) == 3
    assert unique_ids == ["1", "2", "3"]  # Sorted!


def test_summary_deterministic():
    unique_ids = ["10", "20", "30"]  # Already sorted

    results = []
    for _ in range(10):
        summary = generate_summary(unique_ids)
        results.append(summary)

    first = results[0]
    for s in results[1:]:
        assert s == first

    assert first == "Unique IDs: 10, 20, 30"


def test_report_id_consistency():
    records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
    unique_ids = ["100", "200", "300"]

    reports = [create_report(records, unique_ids)["report_id"] for _ in range(10)]

    assert len(set(reports)) == 1, "Report IDs should be deterministic"


def test_cross_process_consistency():
    code = """
from deduplicator import deduplicate_records, generate_summary
records = [{"id": "A"}, {"id": "C"}, {"id": "B"}]
unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
print(summary)
"""

    results = []
    for _ in range(5):
        result = subprocess.check_output(["python", "-c", code], cwd="src", text=True).strip()
        results.append(result)

    assert len(set(results)) == 1
    assert results[0] == "Unique IDs: A, B, C"
