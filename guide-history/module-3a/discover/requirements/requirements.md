# Module 3a: Requirements

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's claims.

## Functional requirements

**FR1: Return the asker's claims only**
The tool returns all expense claims where the employee_id matches the asker, as a JSON list. Each claim includes all nine CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (as a number in rupees), status, decided_by, and submitted_on. Claims are ordered by expense_date descending (newest first).

**FR2: No inputs**
The tool accepts no inputs. The model cannot specify an employee ID in the arguments. The asker's identity comes from the request's `_meta.asker_id`, set by `mcp_runtime.py`, never from the model.

**FR3: Handle missing asker**
If `_meta.asker_id` is not present, the tool raises an error that says "No asker_id in request metadata".

**FR4: Handle employees with no claims**
If the asker has no claims in `data/expense_claims.csv`, the tool returns an empty list `[]`.

## Guardrails

**G1: Identity comes from the system**
The asker's ID is read from `ctx.request_context.meta.asker_id` using `getattr()` (the meta is an object, not a dictionary). The model writes the tool's arguments, so the tool must accept no arguments at all. This prevents the model from requesting another employee's claims.

**How enforced:** A Pydantic input model with no fields validates that the tool receives no arguments. The tool reads the asker with `asker_id_from(ctx)` and raises an error if it's missing.

**G2: No output contamination**
The MCP server communicates over standard output. Any print statement breaks the connection. All logging goes to standard error.

**How enforced:** The tool uses `logger.info()` for logging, which the server configures to write to stderr only.

## Testing

- **FR1 tested by:** `test_an_employee_sees_only_their_own_claims` checks E017 sees only EXP-0033. `test_claims_come_newest_first` checks E012 sees EXP-0031 then EXP-0027 (by expense_date). `test_each_claim_has_the_described_fields` checks all nine fields are present and dates are YYYY-MM-DD.

- **FR2 tested by:** `test_the_tool_takes_no_inputs` checks the tool's input schema has no properties.

- **FR3 tested by:** `test_a_call_with_no_asker_is_refused` checks the tool returns an error when `_meta.asker_id` is absent, and the error mentions "asker".

- **FR4 tested by:** `test_an_unknown_employee_gets_no_claims` checks that E999 (not in the CSV) gets an empty list.

The manual checks (`tools_check.py --as E017` and `--as E012`) verify the tool works through the full MCP runtime stack.
