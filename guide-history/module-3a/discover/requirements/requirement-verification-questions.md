# Module 3a: Requirement verification questions

## Questions

### 1. How should the tool handle an employee ID that exists in employees.csv but has no claims in expense_claims.csv?
**Options:**
A. Return an empty list `[]`
B. Return an error message
C. Return `null`
D. Other (please describe)

**Recommended:** A â€” Return an empty list `[]`. This is the natural response for "no claims found" and matches how database queries typically work.

**[Answer]:** A

---

### 2. When reading expense_claims.csv, should the tool validate that all fields are present, or trust that the CSV is well-formed?
**Options:**
A. Trust the CSV is well-formed; don't add validation beyond what's needed to parse it
B. Validate that every row has all eight fields before including it
C. Validate and log a warning to stderr if a row is malformed, but include it anyway
D. Other (please describe)

**Recommended:** A â€” Trust the CSV is well-formed. The data files are given as working test data, and adding field validation goes beyond the module's scope.

**[Answer]:A

---

### 3. The tests check that claims come "newest first" by expense_date. If two claims have the same expense_date, what order should they appear in?
**Options:**
A. Any order (don't specify a secondary sort)
B. By claim_id ascending (EXP-0027 before EXP-0031)
C. By submitted_on descending (most recently submitted first)
D. Other (please describe)

**Recommended:** A â€” Any order. The test only checks that EXP-0031 comes before EXP-0027 because EXP-0031 has expense_date 2026-12-02 and EXP-0027 has 2026-11-20. No test checks ties.

**[Answer]:A

---

### 4. Should the amount field in the returned JSON be a number or a string?
**Options:**
A. Number (e.g., `4200`) â€” easier for the model to reason about and sum
B. String (e.g., `"4200"`) â€” matches the CSV exactly
C. String with currency symbol (e.g., `"â‚¹4200"`)
D. Other (please describe)

**Recommended:** A â€” Number. The description says "amounts in rupees," implying a numeric value. The model can then sum or compare amounts.

**[Answer]:A

---

### 5. The CSV has eight fields, but should all eight be returned, or only a subset that's useful for answering questions?
**Options:**
A. Return all eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
B. Return all eight plus decided_by (even though it's empty for pending claims)
C. Omit employee_id since the asker already knows their own ID
D. Other (please describe)

**Recommended:** B â€” Return all nine fields from the CSV, including decided_by. The test checks for eight fields but doesn't check that decided_by is *excluded*. Including everything makes the tool more useful: the model can see who approved a claim or that a pending claim has no decider yet.

**[Answer]:B

---

### 6. The tool's error when no asker is provided should say what exactly?
**Options:**
A. "No asker_id in request metadata"
B. "Authentication required"
C. "Missing asker information"
D. Other (please describe)

**Recommended:** A â€” "No asker_id in request metadata". This is specific and helps with debugging. The test checks that the error contains "asker" (case-insensitive).

**[Answer]:A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **CSV location:** The tool reads `data/expense_claims.csv` relative to the project root (where `mcp_runtime.py` starts the server with `cwd=str(PROJECT_FOLDER)`).

2. **CSV encoding:** The CSV is UTF-8 (standard for Python csv module).

3. **Date format:** The expense_date and submitted_on fields in the CSV are already YYYY-MM-DD and return as-is.

4. **Tool name:** The tool is called exactly `get_my_expense_claims` (confirmed by the test constant `TOOL = "get_my_expense_claims"`).

5. **Empty input model:** The Pydantic input model is an empty class (no fields), which FastMCP will use to validate that no arguments are passed.

6. **Logging level:** The tool logs at INFO level to match the existing `search_handbook` tool.
