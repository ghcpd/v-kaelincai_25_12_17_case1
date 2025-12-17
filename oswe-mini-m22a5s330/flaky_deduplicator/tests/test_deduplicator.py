"""Deterministic tests for the fixed deduplicator."""

import os
import subprocess
from deduplicator import deduplicate_records, generate_summary, create_report


def test_basic_deduplication():
    records = [
        {"id": "1", "name": "Alice", "city": "NYC"},
        {"id": "2", "name": "Bob", "city": "LA"},
        {"id": "1", "name": "Alice", "city": "NYC"},  # duplicate
        {"id": "3", "name": "Carol", "city": "SF"},
    ]

    unique_records, unique_ids = deduplicate_records(records)

    assert len(unique_records) == 3
    assert len(unique_ids) == 3
    # IDs should be sorted deterministically
    assert unique_ids == ["1", "2", "3"]


def test_summary_deterministic():
    unique_ids = ["10", "20", "30"]  # already sorted

    results = []
    for _ in range(10):
        summary = generate_summary(unique_ids)
        results.append(summary)

    first_summary = results[0]
    for summary in results[1:]:
        assert summary == first_summary

    assert first_summary == "Unique IDs: 10, 20, 30"


def test_report_id_consistency():
    records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
    unique_ids = ["100", "200", "300"]

    reports = []
    for _ in range(10):
        report = create_report(records, unique_ids)
        reports.append(report["report_id"])

    assert len(set(reports)) == 1, "Report IDs should be deterministic"


def test_cross_process_consistency():
    """Test that results are consistent across different Python processes."""
    code = """
from deduplicator import deduplicate_records, generate_summary
records = [{"id": "A"}, {"id": "C"}, {"id": "B"}]
unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
print(summary)
"""

    results = []
    src_dir = os.path.join(os.path.dirname(__file__), "..", "src")
    for _ in range(5):
        result = subprocess.check_output(
            ["python", "-c", code],
            cwd=src_dir,
            text=True
        ).strip()
        results.append(result)

    assert len(set(results)) == 1
    assert results[0] == "Unique IDs: A, B, C"


def test_full_pipeline():
    records = [
        {"id": "A1", "name": "Alice", "dept": "Engineering"},
        {"id": "B2", "name": "Bob", "dept": "Sales"},
        {"id": "A1", "name": "Alice", "dept": "Engineering"},  # dup
        {"id": "C3", "name": "Carol", "dept": "Marketing"},
        {"id": "B2", "name": "Bob", "dept": "Sales"},  # dup
    ]

    unique_records, unique_ids = deduplicate_records(records)
    report = create_report(unique_records, unique_ids)

    assert report["total_unique"] == 3
    assert len(report["records"]) == 3
    assert report["summary"] == "Unique IDs: A1, B2, C3"
