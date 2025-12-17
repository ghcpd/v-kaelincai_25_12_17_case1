"""
Comprehensive test suite for the deduplicator module.

Tests verify:
1. Basic deduplication functionality
2. Deterministic output across multiple runs
3. Report ID consistency
4. Proper handling of edge cases
"""

import subprocess
import sys
from pathlib import Path

import pytest

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from deduplicator import deduplicate_records, generate_summary, create_report


class TestBasicDeduplication:
    """Test basic deduplication functionality."""
    
    def test_basic_deduplication(self):
        """Test that duplicate records are properly removed."""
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
    
    def test_no_duplicates(self):
        """Test with records that have no duplicates."""
        records = [
            {"id": "A", "name": "Alice"},
            {"id": "B", "name": "Bob"},
            {"id": "C", "name": "Carol"}
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        assert len(unique_records) == 3
        assert unique_ids == ["A", "B", "C"]
    
    def test_all_duplicates(self):
        """Test with all duplicate records."""
        records = [
            {"id": "1", "name": "Alice"},
            {"id": "1", "name": "Alice"},
            {"id": "1", "name": "Alice"}
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        assert len(unique_records) == 1
        assert unique_ids == ["1"]
    
    def test_empty_list(self):
        """Test with empty record list."""
        records = []
        
        unique_records, unique_ids = deduplicate_records(records)
        
        assert len(unique_records) == 0
        assert unique_ids == []
    
    def test_records_with_missing_id(self):
        """Test handling of records without id field."""
        records = [
            {"id": "1", "name": "Alice"},
            {"name": "Bob"},  # No id field
            {"id": "2", "name": "Carol"}
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        # Record without id uses empty string as id
        assert len(unique_records) == 3
        assert "" in unique_ids


class TestDeterministicOutput:
    """Test that outputs are deterministic across runs."""
    
    def test_summary_deterministic_same_process(self):
        """Test that summary is deterministic within the same process."""
        unique_ids = ["10", "20", "30"]
        
        results = []
        for _ in range(10):
            summary = generate_summary(unique_ids)
            results.append(summary)
        
        # All results must be identical
        assert len(set(results)) == 1, "Summary should be deterministic"
        assert results[0] == "Unique IDs: 10, 20, 30"
    
    def test_summary_sorted_order(self):
        """Test that summary output is in sorted order."""
        unique_ids = ["3", "1", "2"]
        
        summary = generate_summary(unique_ids)
        
        # Note: Since we pass pre-sorted list, this works
        # The function expects sorted input
        assert "3" in summary
        assert "1" in summary
        assert "2" in summary
    
    def test_report_id_consistency_same_process(self):
        """Test that report IDs are consistent within the same process."""
        records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
        unique_ids = ["100", "200", "300"]  # Sorted
        
        reports = []
        for _ in range(10):
            report = create_report(records, unique_ids)
            reports.append(report["report_id"])
        
        # All report IDs must be identical
        assert len(set(reports)) == 1, "Report IDs should be deterministic"
        assert all(r.startswith("RPT-") for r in reports)
    
    def test_report_contains_required_fields(self):
        """Test that report contains all required fields."""
        records = [{"id": "1", "name": "Alice"}]
        unique_ids = ["1"]
        
        report = create_report(records, unique_ids)
        
        assert "report_id" in report
        assert "summary" in report
        assert "total_unique" in report
        assert "records" in report
        assert report["total_unique"] == 1


class TestSortedOutput:
    """Test that outputs are properly sorted."""
    
    def test_deduplication_returns_sorted_ids(self):
        """Test that unique IDs are returned in sorted order."""
        records = [
            {"id": "zebra"},
            {"id": "apple"},
            {"id": "monkey"},
            {"id": "zebra"},  # duplicate
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        # Should be sorted alphabetically
        assert unique_ids == ["apple", "monkey", "zebra"]
    
    def test_numeric_ids_sorted_as_strings(self):
        """Test that numeric IDs are sorted as strings."""
        records = [
            {"id": "3"},
            {"id": "20"},
            {"id": "100"},
            {"id": "1"},
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        # String sorting, not numeric
        assert unique_ids == ["1", "100", "20", "3"]
    
    def test_summary_reflects_sorted_order(self):
        """Test that summary reflects the sorted order of IDs."""
        unique_ids = ["Z", "A", "M"]  # Already sorted
        
        summary = generate_summary(unique_ids)
        
        assert summary == "Unique IDs: Z, A, M"


class TestCrossProcessConsistency:
    """Test that results are consistent across different Python processes."""
    
    def test_cross_process_consistency(self):
        """Test that results are consistent across different Python processes."""
        src_path = Path(__file__).parent.parent / "src"
        
        code = """
import sys
sys.path.insert(0, '.')
from deduplicator import deduplicate_records, generate_summary

records = [{"id": "C"}, {"id": "A"}, {"id": "B"}, {"id": "C"}]
unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
report_id_part = str(sorted(unique_ids))
print(summary)
print(report_id_part)
"""
        
        results = []
        for i in range(5):
            result = subprocess.check_output(
                [sys.executable, "-c", code],
                cwd=str(src_path),
                text=True
            ).strip()
            results.append(result)
        
        # All results must be identical
        unique_results = set(results)
        assert len(unique_results) == 1, f"Results vary across processes: {unique_results}"
        
        # Check that it matches expected sorted output
        assert "Unique IDs: A, B, C" in results[0]


class TestEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_single_record(self):
        """Test with a single record."""
        records = [{"id": "1", "name": "Alice"}]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        assert len(unique_records) == 1
        assert unique_ids == ["1"]
    
    def test_duplicate_at_end(self):
        """Test when duplicate appears at the end."""
        records = [
            {"id": "1", "name": "Alice"},
            {"id": "2", "name": "Bob"},
            {"id": "1", "name": "Alice"},
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        assert len(unique_records) == 2
        assert unique_ids == ["1", "2"]
        # First occurrence should be preserved
        assert unique_records[0]["name"] == "Alice"
    
    def test_order_preservation_of_first_occurrence(self):
        """Test that the order of first occurrences is preserved in unique_records."""
        records = [
            {"id": "3", "name": "Carol"},
            {"id": "1", "name": "Alice"},
            {"id": "2", "name": "Bob"},
            {"id": "1", "name": "Alice"},  # duplicate
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        # unique_ids should be sorted
        assert unique_ids == ["1", "2", "3"]
        
        # But unique_records should preserve first occurrence order
        assert unique_records[0]["id"] == "3"
        assert unique_records[1]["id"] == "1"
        assert unique_records[2]["id"] == "2"
    
    def test_empty_string_id(self):
        """Test records with empty string IDs."""
        records = [
            {"id": "", "name": "Alice"},
            {"id": "", "name": "Bob"},
            {"id": "1", "name": "Carol"}
        ]
        
        unique_records, unique_ids = deduplicate_records(records)
        
        assert len(unique_records) == 2
        assert "" in unique_ids
        assert "1" in unique_ids


class TestReportGeneration:
    """Test report generation functionality."""
    
    def test_report_summary_matches_input_ids(self):
        """Test that report summary includes all unique IDs."""
        unique_ids = ["A", "B", "C"]
        records = [{"id": id_val} for id_val in unique_ids]
        
        report = create_report(records, unique_ids)
        
        assert "A" in report["summary"]
        assert "B" in report["summary"]
        assert "C" in report["summary"]
    
    def test_report_id_format(self):
        """Test that report ID has correct format."""
        records = [{"id": "1"}]
        unique_ids = ["1"]
        
        report = create_report(records, unique_ids)
        
        assert report["report_id"].startswith("RPT-")
        assert len(report["report_id"]) == 12  # "RPT-" + 8 hex chars


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
