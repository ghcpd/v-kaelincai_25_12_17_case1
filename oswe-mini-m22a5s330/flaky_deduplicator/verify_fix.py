from deduplicator import deduplicate_records, generate_summary, create_report


def verify_determinism():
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

    if len(set(summaries)) == 1 and len(set(report_ids)) == 1:
        print("\n✅ SUCCESS: All outputs are deterministic!")
        return True
    else:
        print("\n❌ FAILURE: Outputs vary across runs!")
        return False


if __name__ == "__main__":
    import sys
    sys.exit(0 if verify_determinism() else 1)
