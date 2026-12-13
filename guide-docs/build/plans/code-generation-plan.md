# Module 3a: Code generation plan

## Steps

- [x] **Step 1:** Add an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields, to enforce that the tool accepts no arguments.

- [x] **Step 2:** Add the `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` with a docstring that describes what it returns for the AI model: a JSON list of expense claims for the employee who is asking, with all nine fields (claim_id, employee_id, expense_date, vendor, category, amount in rupees as a number, status, decided_by, submitted_on with dates as YYYY-MM-DD), and that it takes no input.

- [x] **Step 3:** Inside the function, read the asker_id using `asker_id_from(ctx)`. If it's None, raise ValueError with the message "No asker_id in request metadata".

- [x] **Step 4:** Log the call to stderr with `logger.info("get_my_expense_claims called by %s", asker_id)`.

- [x] **Step 5:** Read and parse `data/expense_claims.csv` using Python's csv.DictReader. Build a list of claims where the employee_id matches the asker_id.

- [x] **Step 6:** Convert the amount field from string to int for each claim (the CSV stores it as a string, but the tool returns it as a number).

- [x] **Step 7:** Sort the claims list by expense_date descending (newest first). Python's datetime string format YYYY-MM-DD sorts correctly as strings, so we can sort on the string value.

- [x] **Step 8:** Return `json.dumps(claims, ensure_ascii=False)` to match the pattern of `search_handbook`.

- [x] **Step 9:** Run `uv run pytest tests/test_module3a.py` to verify all tests pass.

- [x] **Step 10:** Run `uv run tools_check.py --as E017` and verify it lists EXP-0033 only.

- [x] **Step 11:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 (E012's claims).

- [x] **Step 12:** Run `uv run check.py` to verify code quality passes.
