# Code Generation Plan: Module 5

## Implementation steps

### Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` modules at the top of links.py
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal using `.hexdigest()`
- [x] Verify the output is exactly 64 characters

### Step 2: Implement make_token()
- [x] Join claim_id, decision, and str(expires_at) with dots to form the payload
- [x] Call sign() with the payload and key
- [x] Append the signature to the payload with a dot separator
- [x] Return the complete token string

### Step 3: Implement check_token()
- [x] Strip whitespace from the token
- [x] Handle empty or None tokens by returning ("invalid", "", "")
- [x] Split the token by dots; expect exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and provided_signature
- [x] Validate claim_id matches pattern `EXP-\d+` using a regex or string check
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits and convert to int
- [x] Validate provided_signature is exactly 64 lowercase hexadecimal characters
- [x] If any validation fails, return ("invalid", "", "")
- [x] Reconstruct the payload as claim_id.decision.expiry_str
- [x] Compute the expected signature using sign()
- [x] Compare signatures using `hmac.compare_digest()`, never `==`
- [x] If signatures don't match, return ("invalid", "", "")
- [x] Check if now >= expires_at; if so, return ("expired", claim_id, decision)
- [x] If all checks pass, return ("ok", claim_id, decision)

### Step 4: Implement record_decision()
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: (new_status, 'manager', claim_id)
- [x] Get the row count from cursor.rowcount
- [x] Return True if rowcount == 1 (first click), False otherwise
- [x] Do not call conn.commit() or conn.rollback()

### Step 5: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run check.py` and verify code quality checks pass

### Step 6: Integration testing
- [x] Run `uv run approvals.py list` and verify it shows a waiting claim with links (or note if RC-10 was already decided)
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"
