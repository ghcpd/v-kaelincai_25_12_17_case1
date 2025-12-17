import sys
from pathlib import Path

# Ensure src is importable
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from deduplicator.deduplicator import deduplicate_records
from deduplicator.reporter import generate_summary, create_report
import csv

DATA_FILE = Path(__file__).resolve().parent / "data" / "sample_data.csv"

records = []
with DATA_FILE.open() as fh:
    reader = csv.DictReader(fh)
    for row in reader:
        records.append(row)

unique_records, unique_ids = deduplicate_records(records)
summary = generate_summary(unique_ids)
report = create_report(unique_records, unique_ids)

print("Demo run using data/sample_data.csv")
print("Summary:", summary)
print("Report ID:", report["report_id"])
print("Total unique:", report["total_unique"])
print("Records:", unique_records)
