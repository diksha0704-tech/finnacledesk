# Execution plan: Module 4

## Files to change

### 1. claim_rules.py
Replace the `raise NotImplementedError` line in `decide_claim()` with the implementation. The function will:
- Parse the expense_date string to a date object
- Check FIN-001: look up the grade in rules["meal_limit"], compare amount to limit
- Check FIN-003: calculate age as (today - expense_date).days, compare to rules["max_age_days"]
- Check FIN-008: build a set of (normalized_vendor, expense_date) tuples from earlier_claims, check if the current claim's pair is in the set
- Record all three checks with rule_id, name, checked, and passed
- Determine decision and decided_by based on which rules passed/failed
- Return the result dict

The function will use only Python's standard library (datetime.date.fromisoformat for parsing dates). No new imports beyond what's already in the file.

## Tests to run

1. `uv run pytest tests/test_module4.py` — all 11 tests pass
2. `uv run pytest` — all earlier module tests still pass
3. `uv run check.py` — all checks pass
4. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — claim approved with AUTO-001

## What I will not do

- No changes to the locked test file `tests/test_module4.py`
- No changes to the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- No new dependencies or imports beyond datetime (already imported)
- No calls to AI, files, database, or clock functions inside decide_claim
- No extra features beyond the three rules (FIN-001, FIN-003, FIN-008) and the decision logic
