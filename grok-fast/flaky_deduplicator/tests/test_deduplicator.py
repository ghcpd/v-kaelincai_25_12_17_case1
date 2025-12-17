import pytest
import subprocess
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from deduplicator import deduplicate_records, generate_summary, create_report


class TestDeduplication:
    """Test cases for the deduplication functionality."""

    def test_basic_deduplication(self):
        """Test basic deduplication removes duplicates and preserves order."""
        records = [
            {"id": "1", "name": "Alice"},
            {"id": "2", "name": "Bob"},
            {"id": "1", "name": "Alice"},  # duplicate
            {"id": "3", "name": "Carol"}
        ]

        unique_records, unique_ids = deduplicate_records(records)

        assert len(unique_records) == 3
        assert len(unique_ids) == 3
        assert unique_ids == ["1", "2", "3"]  # Sorted!
        assert unique_records[0]["id"] == "1"
        assert unique_records[1]["id"] == "2"
        assert unique_records[2]["id"] == "3"

    def test_empty_records(self):
        """Test handling of empty record list."""
        records = []
        unique_records, unique_ids = deduplicate_records(records)
        assert unique_records == []
        assert unique_ids == []

    def test_no_duplicates(self):
        """Test when all records are unique."""
        records = [
            {"id": "A", "name": "Alice"},
            {"id": "B", "name": "Bob"},
            {"id": "C", "name": "Carol"}
        ]
        unique_records, unique_ids = deduplicate_records(records)
        assert len(unique_records) == 3
        assert unique_ids == ["A", "B", "C"]

    def test_all_duplicates(self):
        """Test when all records are duplicates."""
        records = [
            {"id": "1", "name": "Alice"},
            {"id": "1", "name": "Alice"},
            {"id": "1", "name": "Alice"}
        ]
        unique_records, unique_ids = deduplicate_records(records)
        assert len(unique_records) == 1
        assert unique_ids == ["1"]

    def test_missing_id_field(self):
        """Test records with missing id field."""
        records = [
            {"name": "Alice"},
            {"id": "2", "name": "Bob"},
            {"name": "Carol"}
        ]
        unique_records, unique_ids = deduplicate_records(records)
        # Records with empty id are treated as duplicates
        assert len(unique_records) == 2
        assert unique_ids == ["", "2"]  # Sorted, empty string first

    def test_summary_deterministic(self):
        """Test that summary generation is deterministic."""
        unique_ids = ["10", "20", "30"]  # Already sorted

        results = []
        for _ in range(10):
            summary = generate_summary(unique_ids)
            results.append(summary)

        # All results must be identical
        first_summary = results[0]
        for summary in results[1:]:
            assert summary == first_summary

        # Should always be in sorted order
        assert first_summary == "Unique IDs: 10, 20, 30"

    def test_report_id_consistency(self):
        """Test that report IDs are consistent across multiple runs."""
        records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
        unique_ids = ["100", "200", "300"]  # Sorted

        reports = []
        for _ in range(10):
            report = create_report(records, unique_ids)
            reports.append(report["report_id"])

        # All report IDs must be identical
        assert len(set(reports)) == 1, "Report IDs should be deterministic"

    def test_cross_process_consistency(self):
        """Test that results are consistent across different Python processes."""
        code = """
import sys
sys.path.insert(0, 'src')
from deduplicator import deduplicate_records, generate_summary
records = [{"id": "A"}, {"id": "C"}, {"id": "B"}]
unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
print(summary)
"""
        
        results = []
        for _ in range(5):
            result = subprocess.check_output(
                [sys.executable, "-c", code],
                cwd=Path(__file__).parent.parent,
                text=True
            ).strip()
            results.append(result)

        # All results must be identical
        assert len(set(results)) == 1
        assert results[0] == "Unique IDs: A, B, C"  # Sorted

    def test_report_structure(self):
        """Test that report has correct structure."""
        records = [{"id": "1", "name": "Test"}]
        unique_ids = ["1"]

        report = create_report(records, unique_ids)

        assert "total_unique" in report
        assert "summary" in report
        assert "report_id" in report
        assert "records" in report

        assert report["total_unique"] == 1
        assert report["summary"] == "Unique IDs: 1"
        assert report["report_id"].startswith("RPT-")
        assert len(report["report_id"]) == 12  # RPT- + 8 chars
        assert report["records"] == records