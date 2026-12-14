# Execution Plan: Module 5

## Files to change

### 1. `links.py` (change)
Fill in the four empty functions:
- `sign()`: Use Python's `hmac` and `hashlib` modules to compute HMAC-SHA256, return as lowercase hex
- `make_token()`: Join the three parts with dots, sign the result, append the signature
- `check_token()`: Parse and validate the token format, verify the signature with timing-safe comparison, check expiry
- `record_decision()`: Execute one UPDATE with WHERE clause including `status = 'manager_review'`, return whether a row was updated

## Tests to run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify:
- Signature computation (HMAC-SHA256 in hex)
- Token creation and parsing
- Signature validation and timing-safe comparison
- Expiry checking
- First-click-wins behavior

### All tests
Run `uv run pytest` to ensure earlier modules still work.

### Integration tests
- `uv run approvals.py list`: Shows waiting claims with links
- `uv run approvals.py decide "<link>"`: Records decision once, refuses second time

### Code quality
Run `uv run check.py` to verify code style and linting.

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `test_module5.py` (these are given and locked)
- No new web routes or pages
- No changes to the token format or database schema
- No logging or error messages added (the caller handles these)
- No additional validation beyond what the requirements specify
- No optimization or refactoring of existing code outside `links.py`

## Order of work

1. Implement `sign()` first (needed by `make_token()`)
2. Implement `make_token()` second (needed to test `check_token()`)
3. Implement `check_token()` third (most complex, with parsing and validation)
4. Implement `record_decision()` last (simplest, independent of the others)
5. Run all tests to verify the implementation
