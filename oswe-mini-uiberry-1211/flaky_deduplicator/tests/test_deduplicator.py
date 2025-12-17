import subprocess
import sys
from deduplicator import deduplicate_records, generate_summary, create_report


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

    # IDs must be sorted and deterministic
    assert unique_ids == ["1", "2", "3"]


def test_summary_deterministic():
    unique_ids = ["10", "20", "30"]  # already sorted

    results = []
    for _ in range(10):
        results.append(generate_summary(unique_ids))

    # all summaries must be identical and in sorted order
    assert len(set(results)) == 1
    assert results[0] == "Unique IDs: 10, 20, 30"


def test_report_id_consistency():
    records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
    unique_ids = ["100", "200", "300"]

    report_ids = []
    for _ in range(10):
        report_ids.append(create_report(records, unique_ids)["report_id"])

    assert len(set(report_ids)) == 1, "Report IDs should be deterministic"


def test_cross_process_consistency():
    """Ensure results are the same across separate Python processes."""
    code = """
from deduplicator import deduplicate_records, generate_summary
records = [{'id': 'A'}, {'id': 'C'}, {'id': 'B'}]
unique_records, unique_ids = deduplicate_records(records)
print(generate_summary(unique_ids))
"""

    results = []
    # Run from the real src/ directory so that the 'deduplicator' package can be imported
    import pathlib
    src_dir = pathlib.Path(__file__).resolve().parents[1] / "src"

    for _ in range(5):
        out = subprocess.check_output([sys.executable, "-c", code], cwd=str(src_dir), text=True).strip()
        results.append(out)

    assert len(set(results)) == 1
    assert results[0] == "Unique IDs: A, B, C"
