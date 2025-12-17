from deduplicator.deduplicator import deduplicate_records
from deduplicator.reporter import generate_summary, create_report

records = [
    {"id": "Z9", "name": "Zoe"},
    {"id": "A1", "name": "Alice"},
    {"id": "M5", "name": "Mike"},
    {"id": "A1", "name": "Alice"},  # duplicate
]

summaries = []
report_ids = []

for i in range(10):
    unique_records, unique_ids = deduplicate_records(records)
    summary = generate_summary(unique_ids)
    report = create_report(unique_records, unique_ids)

    summaries.append(summary)
    report_ids.append(report["report_id"])

    print(f"Run {i+1}: {summary} | Report ID: {report['report_id']}")

print('\nUnique summaries:', set(summaries))
print('Unique report IDs:', set(report_ids))
