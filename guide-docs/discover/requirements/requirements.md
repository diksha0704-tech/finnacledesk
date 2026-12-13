# Requirements: Module 4 — decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three financial rules applied in pure Python code (no AI, no files, no database, no clock).

## Functional requirements

### FR1: Apply three rules in order
The function applies FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection) to every claim. All three checks are recorded in the result, even if earlier checks fail.

**Test:** Run `uv run pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved` and verify the result has three checks with rule_ids FIN-001, FIN-003, FIN-008, all with passed=True.

### FR2: FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade from `rules["meal_limit"]`. A claim at or under the limit passes; over the limit fails. If the grade has no limit in the dict, the check fails (sending to manager review).

**Test:** Run `uv run pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes` (₹2,500 for grade 3 passes) and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2,501 fails). Also `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade string goes to manager).

### FR3: FIN-003 deadline (30 days)
Parse the claim's expense_date (YYYY-MM-DD string) as a date and compare it to today. The age in days is `(today - expense_date).days`. An age of 30 days or less passes; 31 or more fails.

**Test:** Run `uv run pytest tests/test_module4.py::test_thirty_days_old_passes` (expense_date 2026-11-09 passes when today is 2026-12-09, exactly 30 days) and `test_thirty_one_days_old_is_refused_by_fin_003` (2026-11-08 is 31 days old and refused).

### FR4: FIN-008 duplicate detection
Build a set of (normalized_vendor, expense_date) pairs from earlier_claims once, before checking. Normalize each vendor by converting to lowercase, collapsing runs of whitespace to single spaces, and stripping leading/trailing spaces. The claim's vendor and date are a duplicate if the normalized pair is in the set. A duplicate fails this check.

**Test:** Run `uv run pytest tests/test_module4.py::test_a_duplicate_is_refused_by_fin_008` ("Cafe  Aroma " with double space and trailing space matches "CAFE AROMA" from earlier claim on the same date) and `test_same_vendor_on_another_day_is_not_a_duplicate` (same vendor, different date passes).

### FR5: Decision logic
Return a dict with "decision", "decided_by", and "checks":
- If FIN-008 fails (duplicate): decision="refused", decided_by="FIN-008"
- Else if FIN-003 fails (deadline): decision="refused", decided_by="FIN-003"
- Else if FIN-001 fails (over limit or no limit): decision="manager_review", decided_by=""
- Else (all three pass): decision="approved", decided_by="AUTO-001"

When both FIN-003 and FIN-008 fail, FIN-008 takes priority (duplicate wins over deadline).

**Test:** Run `uv run pytest tests/test_module4.py::test_a_duplicate_wins_over_the_deadline` (both fail, decided_by is FIN-008). Run `test_a_claim_that_passes_all_three_rules_is_approved` (all pass, decision="approved", decided_by="AUTO-001").

### FR6: Check recording
Each check is a dict with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: short label (e.g., "Meal limit for grade 3", "Claim age", "Duplicate check")
- `checked`: human-readable string describing what was compared (e.g., "₹2,600 against the grade 3 limit of ₹2,500")
- `passed`: boolean

**Test:** Run `uv run pytest tests/test_module4.py::test_each_check_says_what_was_compared` and verify each check has a truthy "checked" value and a boolean "passed" value.

## Guardrails

### G1: Pure function (no external dependencies)
`decide_claim()` receives all needed data as arguments. It makes no AI calls, reads no files, accesses no database, and does not call `datetime.now()` or any other clock function. This makes the function deterministic, easy to test, and impossible to manipulate via prompt injection in a receipt.

**Enforcement:** The function signature has only four parameters (claim, rules, earlier_claims, today). No imports of requests, openai, google.generativeai, or file/database libraries are added to claim_rules.py. The datetime.date.fromisoformat() function is used only to parse the expense_date string; date.today() is never called.

**Test:** Read claim_rules.py and verify no imports beyond datetime.date. Run the tests with no .env file, no network, and no database connection; all 11 tests pass.

### G2: Code decides, not AI
The decision logic is explicit if/else conditions in Python. The rules are applied by code that cannot be argued with, tricked, or confused by text on a receipt. This is the core safety requirement: a receipt saying "pre-approved" or "pay now" cannot change the decision.

**Enforcement:** The function's logic is a series of comparisons (amount vs limit, date age vs 30, vendor pair in set) with explicit pass/fail results, followed by an explicit decision tree based on which rules failed. No LLM call is made, no prompt is constructed, no text is sent to a model.

**Test:** Read the implementation and verify it's plain Python comparisons and conditionals. Run `uv run pytest tests/test_module4.py` and confirm that a claim with an instruction phrase on the receipt (handled by claim_decision.py's guardrails, not by decide_claim) would still be decided by the rules alone if decide_claim were called directly.

### G3: Fail toward safety
Any ambiguity (no known limit for the grade, malformed data) results in manager_review, never automatic approval. The function approves only when all three rules clearly pass. Refusals (duplicate, late) are enforced by code and cannot be overridden.

**Enforcement:** If the grade is not in rules["meal_limit"], FIN-001 fails and the decision is manager_review. If a rule check fails, the decision is never "approved" unless that rule is overridden by a stronger refusal rule. The logic is: refuse if duplicate or late, approve if all pass, otherwise review.

**Test:** Run `uv run pytest tests/test_module4.py::test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade goes to manager, not approval or refusal). Run `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (over limit is manager_review, not approved).
