import sys
import os
proj_root = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(proj_root, 'src'))
from deduplicator import deduplicate_records, generate_summary
records = [{'id': 'A'}, {'id': 'C'}, {'id': 'B'}]
unique_ids = deduplicate_records(records)[1]
print(generate_summary(unique_ids))
