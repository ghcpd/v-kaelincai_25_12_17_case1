## Task Overview

You need to create a fixed version of a data deduplication tool. The current project has a flaky behavior issue: it uses Python sets for output generation, causing the same input data to produce different output strings and report IDs across different runs.

## Project Background

This is a Python data cleaning tool that removes duplicate records from CSV files and generates deduplication reports. The project has a critical non-deterministic behavior issue:

### Current Issues

1. **Flaky Behavior - Same Input Produces Different Outputs**:
   ```python
   records = [
       {"id": "1", "name": "Alice"},
       {"id": "2", "name": "Bob"},
       {"id": "1", "name": "Alice"},  # duplicate
       {"id": "3", "name": "Carol"}
   ]
   
   unique_records, unique_ids = deduplicate_records(records)
   
   # First run
   summary1 = generate_summary(unique_ids)
   # "Unique IDs: 1, 2, 3"
   
   # Second run (new Python process)
   summary2 = generate_summary(unique_ids)
   # "Unique IDs: 2, 3, 1"  # Different order!
   
   # Third run
   summary3 = generate_summary(unique_ids)
   # "Unique IDs: 3, 1, 2"  # Different again!
   ```

2. **Root Cause**:
   - Functions return Python sets with undefined iteration order
   - Code iterates over sets to generate output strings
   - Set iteration order depends on `PYTHONHASHSEED` (varies across processes)
   - Same set → different iteration orders → different outputs
   - Report IDs (based on summary hashes) also vary

3. **Impact**:
   - Tests are flaky: pass in one process, fail in another
   - CI/CD pipelines are unstable
   - Same data generates different report IDs
   - Difficult to debug and reproduce

### Technical Details

**Python's Hash Randomization**:
- Since Python 3.3, dictionary and set iteration order depends on `PYTHONHASHSEED`
- Each Python process can have a different hash seed (security feature)
- Set iteration order: **undefined** and **non-deterministic across processes**

**Bug Location 1 - `deduplicator.py`**:
```python
def deduplicate_records(records):
    seen_ids = set()
    unique_records = []
    
    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)
    
    # BUG: Returning a set with undefined iteration order
    return unique_records, seen_ids
```

**Bug Location 2 - `reporter.py`**:
```python
def generate_summary(unique_ids):
    # BUG: Iterating over set - order is undefined!
    ids_str = ", ".join(str(id) for id in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary

def create_report(records, unique_ids):
    summary = generate_summary(unique_ids)
    
    # BUG: Hash depends on summary, which depends on set order
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]
    
    return {
        "report_id": f"RPT-{report_hash}",  # Changes across runs!
        "summary": summary,
        # ...
    }
```

## Fix Requirements

Please create a complete fixed version of the project with the following requirements:

### 1. Project Structure

Maintain the original project structure:
```
flaky_deduplicator/
├── README.md                    # Project documentation
├── requirements.txt             # Dependencies (pytest only)
├── pytest.ini                   # pytest configuration
├── data/
│   └── sample_data.csv         # Sample CSV data
├── src/
│   └── deduplicator/
│       ├── __init__.py
│       ├── deduplicator.py     # Core deduplication logic
│       └── reporter.py         # Report generation
└── tests/
    └── test_deduplicator.py    # Test cases
```

### 2. Core Fix Content

**Fix `deduplicator.py` - Return Sorted Lists Instead of Sets**:

#### Current (Buggy) Version

```python
def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], set]:
    seen_ids = set()
    unique_records = []
    
    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)
    
    # BUG: Returning set
    return unique_records, seen_ids
```

#### Fixed Version

```python
def deduplicate_records(records: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Remove duplicate records based on 'id' field.
    
    Args:
        records: List of record dictionaries
    
    Returns:
        Tuple of (unique_records, sorted_unique_ids)
        - unique_records: List of deduplicated records (order preserved from input)
        - sorted_unique_ids: SORTED list of unique IDs (deterministic order)
    """
    seen_ids = set()
    unique_records = []
    
    for record in records:
        record_id = record.get("id", "")
        if record_id not in seen_ids:
            seen_ids.add(record_id)
            unique_records.append(record)
    
    # FIX: Convert set to sorted list for deterministic output
    sorted_unique_ids = sorted(seen_ids)
    
    return unique_records, sorted_unique_ids
```

**Key Changes**:
1. Return type: `set` → `List[str]`
2. Add `sorted_unique_ids = sorted(seen_ids)` before returning
3. Return sorted list instead of set

**Fix `reporter.py` - Accept Lists Instead of Sets**:

#### Current (Buggy) Version

```python
def generate_summary(unique_ids: Set[str]) -> str:
    # BUG: Iterating over set
    ids_str = ", ".join(str(id) for id in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary

def create_report(records: List[Dict[str, str]], unique_ids: Set[str]) -> Dict[str, any]:
    summary = generate_summary(unique_ids)
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]
    
    report = {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records
    }
    return report
```

#### Fixed Version

```python
def generate_summary(unique_ids: List[str]) -> str:
    """
    Generate a summary string from unique IDs.
    
    Args:
        unique_ids: SORTED list of unique record IDs (must be sorted for determinism)
    
    Returns:
        Deterministic summary string
    """
    # unique_ids is already sorted, so output is deterministic
    ids_str = ", ".join(str(id) for id in unique_ids)
    summary = f"Unique IDs: {ids_str}"
    return summary

def create_report(records: List[Dict[str, str]], unique_ids: List[str]) -> Dict[str, any]:
    """
    Create a deduplication report.
    
    Args:
        records: List of unique records
        unique_ids: SORTED list of unique IDs (must be sorted for determinism)
    
    Returns:
        Deterministic report dictionary with summary, count, and hash
    """
    summary = generate_summary(unique_ids)
    
    # Now hash is deterministic because summary is deterministic
    report_hash = hashlib.md5(summary.encode()).hexdigest()[:8]
    
    report = {
        "total_unique": len(unique_ids),
        "summary": summary,
        "report_id": f"RPT-{report_hash}",
        "records": records
    }
    
    return report
```

**Key Changes**:
1. Parameter type: `Set[str]` → `List[str]`
2. Add docstring clarifying that input must be sorted
3. No iteration order issues since list order is defined

### 3. Test Case Updates

Update `test_deduplicator.py`:

#### Must Pass Tests

1. **Basic functionality test**:
   ```python
   def test_basic_deduplication():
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
   ```

2. **Determinism test** (must pass 100% of the time):
   ```python
   def test_summary_deterministic():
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
   ```

3. **Report ID consistency test**:
   ```python
   def test_report_id_consistency():
       records = [{"id": "100"}, {"id": "200"}, {"id": "300"}]
       unique_ids = ["100", "200", "300"]  # Sorted
       
       reports = []
       for _ in range(10):
           report = create_report(records, unique_ids)
           reports.append(report["report_id"])
       
       # All report IDs must be identical
       assert len(set(reports)) == 1, "Report IDs should be deterministic"
   ```

4. **Cross-process test** (advanced):
   ```python
   import subprocess
   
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
       for _ in range(5):
           result = subprocess.check_output(
               ["python", "-c", code],
               cwd="src",
               text=True
           ).strip()
           results.append(result)
       
       # All results must be identical
       assert len(set(results)) == 1
       assert results[0] == "Unique IDs: A, B, C"  # Sorted
   ```

### 4. Documentation Updates

Update `README.md`:
- Indicate this is the fixed version
- Explain the fix: "Now uses sorted lists instead of sets for deterministic output"
- Update usage examples to show deterministic behavior
- Add a section on "What Was Fixed" explaining the bug
- Ensure all code examples reflect the fixed version

### 5. Code Quality Requirements

- ✅ Maintain type annotations (use `List[str]` instead of `Set[str]`)
- ✅ Add clear docstrings explaining ordering requirements
- ✅ All tests must pass **100% of the time** (no flakiness)
- ✅ Code should follow Python PEP 8 standards
- ✅ No reliance on undefined behavior (set iteration order)

### 6. Important Principles

**The Fix in One Sentence**: 
> Convert sets to sorted lists before any operation that depends on order (string generation, hashing, comparison).

**Pattern to Follow**:
```python
# Step 1: Use set for deduplication (fast)
seen = set()
for item in items:
    seen.add(item)

# Step 2: Convert to sorted list for output
sorted_items = sorted(seen)

# Step 3: Use sorted list for deterministic operations
output = ", ".join(sorted_items)
```

**What NOT to Do**:
- ❌ Don't iterate directly over sets for output
- ❌ Don't rely on "it seems to work" - set order is undefined
- ❌ Don't use `list(set(...))` without sorting
- ❌ Don't assume set order is stable

**What TO Do**:
- ✅ Always use `sorted(set(...))` when order matters
- ✅ Document ordering requirements in docstrings
- ✅ Test across multiple processes
- ✅ Use type hints to indicate `List[str]` (ordered) vs `Set[str]` (unordered)

## Expected Output

Generate a complete, ready-to-run project that meets the following criteria:

1. ✅ **All tests pass consistently**: Running `pytest` 20 times should pass all tests every time
2. ✅ **Deterministic output**: Same input always produces same output
3. ✅ **Sorted lists everywhere**: No direct set iteration for output generation
4. ✅ **Clear documentation**: Explain what was fixed and why
5. ✅ **Maintains original structure**: Keep same file organization

## Verification Method

The fixed project should pass the following verification:

### Automated Test Verification

```powershell
# Install dependencies
pip install -r requirements.txt

# Run tests multiple times - should pass every time
for ($i=1; $i -le 20; $i++) {
    Write-Host "Test run $i"
    pytest tests/ -v
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FAILED at run $i"
        exit 1
    }
}
Write-Host "All 20 test runs passed!"
```

### Manual Verification Script

```python
# verify_fix.py
from deduplicator import deduplicate_records, generate_summary, create_report

def verify_determinism():
    """Verify that the fix makes output deterministic."""
    
    records = [
        {"id": "Z9", "name": "Zoe"},
        {"id": "A1", "name": "Alice"},
        {"id": "M5", "name": "Mike"},
        {"id": "A1", "name": "Alice"},  # duplicate
    ]
    
    print("Running deduplication 10 times...")
    summaries = []
    report_ids = []
    
    for i in range(10):
        unique_records, unique_ids = deduplicate_records(records)
        summary = generate_summary(unique_ids)
        report = create_report(unique_records, unique_ids)
        
        summaries.append(summary)
        report_ids.append(report["report_id"])
        
        print(f"Run {i+1}: {summary} | Report ID: {report['report_id']}")
    
    # Verify all are identical
    if len(set(summaries)) == 1 and len(set(report_ids)) == 1:
        print("\n✅ SUCCESS: All outputs are deterministic!")
        print(f"   Summary: {summaries[0]}")
        print(f"   Report ID: {report_ids[0]}")
        return True
    else:
        print("\n❌ FAILURE: Outputs vary across runs!")
        print(f"   Unique summaries: {set(summaries)}")
        print(f"   Unique report IDs: {set(report_ids)}")
        return False

if __name__ == "__main__":
    import sys
    sys.exit(0 if verify_determinism() else 1)
```

### Cross-Process Verification

```powershell
# Run in multiple separate processes
Write-Host "Testing across multiple Python processes..."
$results = @()

for ($i=1; $i -le 10; $i++) {
    $output = python -c "from deduplicator import deduplicate_records, generate_summary; records = [{'id': '3'}, {'id': '1'}, {'id': '2'}]; unique_records, unique_ids = deduplicate_records(records); print(generate_summary(unique_ids))"
    $results += $output
    Write-Host "Process $i : $output"
}

$unique = $results | Select-Object -Unique
if ($unique.Count -eq 1 -and $unique[0] -eq "Unique IDs: 1, 2, 3") {
    Write-Host "`n✅ Cross-process test PASSED - all outputs identical and sorted"
} else {
    Write-Host "`n❌ Cross-process test FAILED - outputs vary"
    $unique | ForEach-Object { Write-Host "  $_" }
}
```

## Common Mistakes to Avoid

### ❌ Mistake 1: Partial Fix

```python
# WRONG: Only sorting sometimes
def deduplicate_records(records):
    seen_ids = set()
    # ... deduplication logic ...
    
    # Bug: Returning set in some cases
    if some_condition:
        return unique_records, sorted(seen_ids)
    else:
        return unique_records, seen_ids  # Still returning set!
```

**Fix**: Always return sorted list, no exceptions.

### ❌ Mistake 2: Sorting at Wrong Place

```python
# WRONG: Sorting in reporter, not in deduplicator
def deduplicate_records(records):
    # ...
    return unique_records, seen_ids  # Still a set

def generate_summary(unique_ids):
    # Sorting here is too late if unique_ids is used elsewhere
    sorted_ids = sorted(unique_ids)
    return f"Unique IDs: {', '.join(sorted_ids)}"
```

**Fix**: Sort at the source (deduplicator), not at every usage point.

### ❌ Mistake 3: Forgetting Type Hints

```python
# WRONG: Type hints still say Set
def deduplicate_records(records) -> Tuple[List[Dict], Set[str]]:
    # ...
    return unique_records, sorted(seen_ids)  # Returns list, type says set!
```

**Fix**: Update type hints to match actual return type.

### ❌ Mistake 4: Not Testing Cross-Process

```python
# INSUFFICIENT: Only testing in same process
def test():
    result1 = function()
    result2 = function()
    assert result1 == result2  # May pass even with bug!
```

**Fix**: Add subprocess tests or run pytest in multiple processes.

## Key Learning Points

1. **Set iteration order is undefined**: Never assume sets iterate in any particular order
2. **Hash randomization is by design**: `PYTHONHASHSEED` varies for security reasons
3. **`sorted()` is your friend**: Always sort sets before generating output
4. **Test across processes**: Bugs may hide in single-process tests
5. **Type hints matter**: Use `List[str]` vs `Set[str]` to indicate ordering guarantees
6. **Document ordering requirements**: Make it clear when inputs must be sorted

## Summary Checklist

Before submitting the fixed version, verify:

- [ ] `deduplicate_records()` returns `List[str]`, not `Set[str]`
- [ ] Return value is sorted: `sorted(seen_ids)`
- [ ] `generate_summary()` accepts `List[str]` parameter
- [ ] `create_report()` accepts `List[str]` parameter
- [ ] All type hints updated from `Set[str]` to `List[str]`
- [ ] All tests pass 20 times in a row
- [ ] Cross-process test added and passing
- [ ] Documentation explains the fix
- [ ] No direct iteration over sets for output

---

**Please generate the complete fixed version of the project based on the above requirements. The key change is: return `sorted(seen_ids)` instead of `seen_ids` in `deduplicate_records()`, and update all downstream code to accept and expect sorted lists.**
