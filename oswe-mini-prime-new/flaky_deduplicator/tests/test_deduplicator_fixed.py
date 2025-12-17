import subprocess
from deduplicator.deduplicator import deduplicate_records
from deduplicator.reporter import generate_summary, create_report
from pathlib import Path


def test_basic_deduplication_fixed():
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


def test_summary_deterministic_fixed():
    unique_ids = ["10", "20", "30"]  # Already sorted

    results = [generate_summary(unique_ids) for _ in range(10)]

    # All results must be identical
    first_summary = results[0]
    for summary in results[1:]:
        assert summary == first_summary

    # Should always be in sorted order
    assert first_summary == "Unique IDs: 10, 20, 30"


def test_report_id_consistency_fixed():
    records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
    unique_ids = ["100", "200", "300"]  # Sorted

    reports = [create_report(records, unique_ids)["report_id"] for _ in range(10)]

    # All report IDs must be identical
    assert len(set(reports)) == 1, "Report IDs should be deterministic"


def test_cross_process_consistency_fixed():
    """Test that results are consistent across different Python processes."""
    code = """
from deduplicator.deduplicator import deduplicate_records
from deduplicator.reporter import generate_summary
records = [{"id": "A"}, {"id": "C"}, {"id": "B"}]
unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
print(summary)
"""

    results = []
    src_dir = str(Path(__file__).resolve().parents[1] / "src")
    for _ in range(5):
        result = subprocess.check_output(
            ["python", "-c", code],
            cwd=src_dir,
            text=True,
        ).strip()
        results.append(result)

    # All results must be identical
    assert len(set(results)) == 1
    assert results[0] == "Unique IDs: A, B, C"  # Sorted
