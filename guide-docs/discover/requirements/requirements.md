# Requirements: Module 5 — Signed approval links with "first click wins"

## Goal
Implement four functions in `links.py` that create and validate cryptographically signed approval links, ensuring that links cannot be forged and that only the first decision on a claim is recorded.

## Functional Requirements

### FR1: Create cryptographic signatures
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key, returning 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex()` verifies that sign() produces the correct HMAC-SHA256 output in hex format, that different inputs produce different signatures, and that all characters are lowercase hex digits.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` creates a token in the format `claim_id.decision.expires_at.signature` where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** The test `test_a_good_link_works()` verifies that make_token() produces tokens in the correct format with exactly three dots and the right structure.

### FR3: Validate token signatures
`check_token(token, key, now)` validates a token's format and signature. It returns `("invalid", "", "")` if the token has the wrong format (claim ID not matching EXP-\d+, decision not "approve" or "reject", expiry not 1-12 digits, signature not 64 hex characters) or if the signature doesn't match.

**Test:** The tests `test_a_good_link_works()`, `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, and `test_a_badly_formed_token_is_refused()` verify signature validation and format checking.

### FR4: Check token expiry
`check_token()` returns `("expired", claim_id, decision)` if the current time `now` is at or after `expires_at`, even when the signature is valid.

**Test:** The test `test_an_expired_link_is_refused()` verifies that tokens at or after their expiry time are marked expired, returning the claim_id and decision for logging purposes.

### FR5: Record first decision only
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to 'manager' only if the claim's current status is 'manager_review'. It returns True if a row was updated (first click), False if no row was updated (second click or claim not waiting).

**Test:** The tests `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify the first-click-wins behavior.

## Guardrails

### G1: Signature comparison must be timing-safe
Signatures must be compared using `hmac.compare_digest()`, never with `==`, to prevent timing attacks where an attacker measures comparison time to guess the correct signature byte by byte.

**How enforced:** The code uses `hmac.compare_digest(computed_signature, provided_signature)` in check_token(). The checklist at Code generation plan stage requires this explicitly.

### G2: Race-condition-free decision recording
Two simultaneous clicks must not both record a decision. The database update must use a WHERE clause that includes `status = 'manager_review'` so the second update finds no matching row.

**How enforced:** record_decision() uses a single UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The row count determines if this was the first click. No separate read-then-write that could allow both clicks to pass.

### G3: Transaction ownership
record_decision() does not commit the transaction; the caller (approvals.py) manages the transaction and can roll back if needed.

**How enforced:** record_decision() performs only the UPDATE query and returns. It calls neither `conn.commit()` nor `conn.rollback()`. The test functions verify this by not committing and checking results directly.

### G4: Secret key confidentiality
The secret key must never be printed, logged, or committed to version control.

**How enforced:** None of the four functions log or print the key. The key is passed as a parameter and used only for cryptographic operations. The file `data/approval.key` is already in .gitignore. The Finish checklist includes a grep check that finds no keys in staged files.

## Success Criteria

The module is complete when:
- `uv run pytest tests/test_module5.py` passes all tests
- `uv run pytest` passes all tests from earlier modules
- `uv run approvals.py list` shows a waiting claim with Approve and Reject links
- `uv run approvals.py decide "<link>"` records the decision on first run, refuses on second run
- `uv run check.py` passes
- Staged files contain no secret keys
