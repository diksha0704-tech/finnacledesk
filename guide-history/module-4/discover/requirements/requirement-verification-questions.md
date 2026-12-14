# Requirement verification questions: Module 4

## Assumptions
1. The three rules run in the order stated: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate), and all checks are recorded even if an earlier check fails.
2. When comparing dates for the age calculation, today's date counts as day 0 (so 30 days old means exactly 30 calendar days before today passes, 31 fails).
3. Vendor normalization removes all extra whitespace (multiple spaces become one) and ignores case, but preserves the actual characters (no accent stripping or other Unicode normalization).
4. If the employee's grade has no meal limit in the rules dict, the claim goes to manager review (not refused, not approved).
5. The expense_date string is always in YYYY-MM-DD format and valid.
6. When multiple rules fail, the decision uses the first refusal in rule order: FIN-008 (duplicate) wins over FIN-003 (deadline) if both fail.

---

## Question 1: Check recording when rules fail
When a claim fails one rule (for example, over the meal limit), should decide_claim still run and record the other two checks (deadline and duplicate), or stop at the first failure?

A. Record all three checks every time, regardless of pass/fail  
B. Stop at the first failure and return only checks up to that point  
C. Skip remaining checks after a failure, but record them as "not checked"  
D. Other (please describe)  

**Recommended:** A — the tests expect all three checks in the result, and recording everything helps with transparency and debugging.

[Answer]:A

---

## Question 2: Vendor normalization details
When normalizing vendor names for duplicate detection, which approach should I use?

A. Convert to lowercase, collapse all runs of whitespace (including leading/trailing) to single spaces, then strip leading/trailing spaces  
B. Convert to lowercase, replace each whitespace character with a single space, then strip  
C. Convert to lowercase and remove all whitespace entirely  
D. Other (please describe)  

**Recommended:** A — matches the test case where "Cafe  Aroma " (trailing space, double internal space) equals "CAFE AROMA".

[Answer]:A

---

## Question 3: Date age calculation boundary
When calculating if an expense is within the 30-day limit, should the comparison be:

A. (today - expense_date).days <= 30 (so 30 days old passes, 31 fails)  
B. (today - expense_date).days < 30 (so 29 days passes, 30 fails)  
C. The expense_date must be >= (today - 30 days)  
D. Other (please describe)  

**Recommended:** A — the docstring says "30 days passes, 31 fails" and test shows expense_date "2026-11-09" passes when today is "2026-12-09" (exactly 30 days).

[Answer]:A

---

## Question 4: Earlier claims format
The earlier_claims list contains dicts with at least "vendor" and "expense_date". Should I assume:

A. Those two keys are always present and the values are always valid (non-empty strings, date in YYYY-MM-DD format)  
B. Guard against missing keys or empty/null values  
C. The function should validate and skip malformed earlier claims  
D. Other (please describe)  

**Recommended:** A — the tests pass clean data, and the function's docstring describes it as coming from claims_store which would provide valid data.

[Answer]:A

---

## Question 5: Decision priority when multiple rules fail
If both the deadline check (FIN-003) and duplicate check (FIN-008) fail, which decided_by should be returned?

A. FIN-008 (duplicate), because it's checked last in the rule order  
B. FIN-003 (deadline), because it's checked earlier in the rule order  
C. The first one that failed during execution  
D. Other (please describe)  

**Recommended:** A — the test "test_a_duplicate_wins_over_the_deadline" expects decided_by to be "FIN-008" when both fail. Duplicates are the stronger rejection.

[Answer]:A

---

## Question 6: Check structure details
Each check dict must have rule_id, name, checked, and passed. What should the "checked" and "name" fields contain?

A. "checked" is a human-readable string describing what was compared (e.g., "₹2,600 against the grade 3 limit of ₹2,500"); "name" is a short label (e.g., "Meal limit for grade 3")  
B. "checked" and "name" are both fixed strings from the rule descriptions  
C. "checked" should be a structured dict with the actual values compared  
D. Other (please describe)  

**Recommended:** A — the test checks that "checked" is truthy and "passed" is a bool, implying "checked" is descriptive text showing the comparison.

[Answer]:A
