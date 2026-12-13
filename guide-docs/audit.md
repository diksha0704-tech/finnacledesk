# Module 4 audit trail

## Start, 2026-12-13T11:34:31Z
**Student said:**
```
<role>
Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.
- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.
- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.
</given>

<task>
Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.
</task>

<rules>
- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.
- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a
```

**Done:** Read the module prompt and the existing files: `claim_rules.py` with the empty function and its contract, `claim_decision.py` showing how it's called, and `tests/test_module4.py` with the locked tests.

**Decision:** Created guide-docs structure and audit trail. Ready to move to Requirements stage.

## Start, 2026-12-13T11:40:07Z
**Student said:** "The project summary is correct. One correction: my actual `uv run pytest tests/test_module4.py` output showed 11 failed tests, not 12.

Please continue to the Requirements stage. First create the verification questions file and list your assumptions. Ask me the questions before writing the requirements document. Do not write implementation code yet."

**Done:** Noted the correction about test count (11 tests total, currently 11 failing because decide_claim raises NotImplementedError).

**Decision:** Moving to Requirements stage. Creating verification questions file now.

## Requirements, 2026-12-13T11:43:57Z
**Student said:** "done"

**Done:** Wrote requirements.md covering the goal (decide claims in pure Python), six functional requirements (three rules in order, decision logic, check recording), and three guardrails (pure function, code decides not AI, fail toward safety). Each requirement has its test command.

**Decision:** Requirements document is complete. Ready for student approval before moving to Execution plan stage.

## Requirements approved, 2026-12-13T11:45:26Z
**Student said:** "approve"

**Done:** Requirements approved.

**Decision:** Moving to Execution plan stage.

## Execution plan, 2026-12-13T11:45:26Z
**Student said:** (continuing after approval)

**Done:** Wrote execution-plan.md listing the one file to change (claim_rules.py with the decide_claim implementation), the four tests to run, and what will not be done (no changes to locked tests or given files, no new dependencies, no external calls).

**Decision:** Execution plan is complete. Ready for student approval before moving to Code generation plan stage.

## Execution plan approved, 2026-12-13T11:46:20Z
**Student said:** "approve"

**Done:** Execution plan approved.

**Decision:** Moving to Code generation plan stage.

## Code generation plan, 2026-12-13T11:46:20Z
**Student said:** (continuing after approval)

**Done:** Wrote code-generation-plan.md with 12 checkboxed steps: helper function for vendor normalization, parse date, three rule checks (each recording rule_id, name, checked, passed), collect checks, determine decision, return result, then four test runs.

**Decision:** Code generation plan is complete. Ready for student approval before writing code.

## Code generation plan approved, 2026-12-13T11:47:13Z
**Student said:** "approve"

**Done:** Code generation plan approved.

**Decision:** Moving to Code and test run stage. Writing the implementation now.

## Code and test run, 2026-12-13T11:50:53Z
**Student said:** (continuing after approval)

**Done:** Implemented decide_claim() with helper function _normalize_vendor(), three rule checks (FIN-001 meal limit by grade, FIN-003 deadline at 30 days, FIN-008 duplicate with normalized vendor matching), decision logic (duplicate refused by FIN-008, late refused by FIN-003, over-limit or no-limit to manager_review, all passed approved by AUTO-001), and check recording. All tests pass.

**Test results:**
- `uv run pytest tests/test_module4.py`: "============================= 11 passed in 0.05s =============================="
- `uv run pytest`: 43 passed in 40.17s (all earlier tests still pass)
- `uv run check.py`: "Results: 8/8 checks passed ✓ All checks passed! FinnacleDesk is ready to use."
- Receipt test RC-14 for E012: "Approved automatically (AUTO-001). Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800" with all six checks passed (FIN-001, FIN-003, FIN-008, plus three AUTO-001 guardrails)

**Decision:** Code and test run complete. Ready for student approval and done checks before moving to Finish.

## Code and test run approved, 2026-12-13T11:52:46Z
**Student said:** "approve"

**Done:** Code and test run approved. Student has completed the done checks.

**Decision:** Moving to Finish stage. Writing audit entry and updating guide-state before commit.

## Finish, 2026-12-13T11:52:53Z

**Module 4 complete.**

**What was built:**
Implemented `decide_claim()` in `claim_rules.py` with three financial rules applied in pure Python code:
- FIN-001: Meal limit by employee grade (₹1,500 for grade 1, ₹2,000 for grade 2, ₹2,500 for grade 3)
- FIN-003: 30-day deadline (expenses 30 days old or less pass, 31+ days are refused)
- FIN-008: Duplicate detection (same normalized vendor and date as an earlier claim)

The function is deterministic and secure: no AI calls, no file access, no database queries, no clock. Everything it needs arrives as arguments. A receipt with text saying "pre-approved" or "pay now" cannot change the decision because code decides on the facts, not an AI that could be fooled.

**Decision logic:**
- Duplicate → refused (FIN-008)
- Past deadline → refused (FIN-003)
- Over limit or no limit known → manager_review
- All three rules pass → approved (AUTO-001)

**Files changed:**
- `claim_rules.py`: Added `_normalize_vendor()` helper and implemented `decide_claim()` (108 lines)

**All tests pass:**
- Module 4 tests: 11/11
- All project tests: 43/43
- Project checks: 8/8
- Receipt test RC-14: approved with AUTO-001

**Verification:**
The function makes decisions that cannot be manipulated by prompt injection because the logic is explicit Python conditionals comparing numbers and dates. The three guardrails are enforced: pure function (no external dependencies), code decides not AI (no LLM calls), and fail toward safety (ambiguous cases go to manager review, never to automatic approval).

**Ready for commit.**
