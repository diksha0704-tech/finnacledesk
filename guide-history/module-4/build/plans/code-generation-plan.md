# Code generation plan: Module 4

## Steps

- [x] **Step 1:** Create a helper function `_normalize_vendor(vendor: str) -> str` that converts the vendor string to lowercase, splits on whitespace, joins with single spaces, and strips leading/trailing spaces. This keeps the duplicate check logic clean and testable.

- [x] **Step 2:** Parse the claim's expense_date from string (YYYY-MM-DD) to a date object using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 3:** Implement FIN-001 meal limit check. Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade is not in the dict or the grade is empty, the check fails (passed=False). Otherwise compare `claim["amount"]` to the limit: passed is True if amount <= limit. Record the check with rule_id="FIN-001", name describing the grade, checked showing the amount vs limit comparison, and passed.

- [x] **Step 4:** Implement FIN-003 deadline check. Calculate age in days as `(today - expense_date).days`. Compare to `rules["max_age_days"]`: passed is True if age <= max_age_days. Record the check with rule_id="FIN-003", name="Claim age", checked showing the age and limit, and passed.

- [x] **Step 5:** Implement FIN-008 duplicate check. Build a set of (normalized_vendor, expense_date_string) tuples by iterating over earlier_claims. For each earlier claim, normalize the vendor and add the tuple. Then normalize the current claim's vendor and check if its tuple is in the set: passed is False if found (is a duplicate), True otherwise. Record the check with rule_id="FIN-008", name="Duplicate check", checked describing what was looked for, and passed.

- [x] **Step 6:** Collect all three checks into a list in order: FIN-001, FIN-003, FIN-008.

- [x] **Step 7:** Determine the decision and decided_by based on the check results. If FIN-008 failed (duplicate), return decision="refused" and decided_by="FIN-008". Else if FIN-003 failed (deadline), return decision="refused" and decided_by="FIN-003". Else if FIN-001 failed (over limit or no limit), return decision="manager_review" and decided_by="". Else (all passed), return decision="approved" and decided_by="AUTO-001".

- [x] **Step 8:** Return the result dict with keys: decision, decided_by, checks.

- [x] **Step 9:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 10:** Run `uv run pytest` and verify all earlier tests still pass.

- [x] **Step 11:** Run `uv run check.py` and verify all checks pass.

- [x] **Step 12:** Run the receipt test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify the claim is approved with AUTO-001.
