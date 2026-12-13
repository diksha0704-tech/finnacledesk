# Module 3a: Execution plan

## Files to change

1. **`finnacle_mcp_server/server.py`**: Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The new tool will:
   - Use the `@mcp.tool()` decorator
   - Accept `ctx: Context` as its only parameter
   - Have an empty Pydantic input model to enforce no arguments
   - Read the asker with `asker_id_from(ctx)`
   - Read and parse `data/expense_claims.csv`
   - Filter claims by employee_id, sort by expense_date descending
   - Return JSON with all nine fields, amount as a number

## Files that will not change

- `mcp_runtime.py`: already passes asker_id in _meta
- `tests/test_module3a.py`: locked, do not modify
- `data/expense_claims.csv` and `data/employees.csv`: given data files
- `pyproject.toml`: dependencies already pinned
- All other application files

## Tests to run

1. **`uv run pytest tests/test_module3a.py`**: Run all locked tests to verify the tool works correctly
2. **`uv run tools_check.py --as E017`**: Manual check that E017 sees only EXP-0033
3. **`uv run tools_check.py --as E012`**: Manual check that E012 sees only their claims (EXP-0031, EXP-0027)
4. **`uv run check.py`**: Verify code quality and linting

## What will not be done

- No new test files (the locked tests cover all requirements)
- No changes to the MCP runtime or connection handling
- No validation beyond what's needed to parse the CSV (we trust the data files are well-formed)
- No CLI or web interface changes (the chat page cannot use this tool until module 3b builds the agent)
