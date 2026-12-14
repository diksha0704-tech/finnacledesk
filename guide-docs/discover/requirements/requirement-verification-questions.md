# Requirements Verification Questions: Module 5

I've read the existing code and I understand what needs to be built. The four functions are well-defined by their docstrings and the test file. Here are my questions about edge cases and implementation choices:

## Question 1: Token parsing strictness
When check_token() encounters a token, should it accept variations in whitespace (such as leading/trailing spaces)?

A. Strip whitespace before parsing (recommended)
B. Reject any token with whitespace as invalid
C. Accept whitespace only before or after, not within the token
D. Other (please describe)

**Why I recommend A:** The test file doesn't test this directly, but approvals.py calls `token.strip()` before passing it to check_token, suggesting whitespace tolerance is expected. This makes the function more robust.

[Answer]:A

## Question 2: Claim ID format validation
Should check_token() validate that the claim_id matches the pattern `EXP-\d+`, or just extract whatever is between the dots?

A. Validate the pattern strictly (EXP- followed by digits) (recommended)
B. Accept any non-empty string before the first dot
C. Only validate that it contains no dots or special characters
D. Other (please describe)

**Why I recommend A:** The test file and docstring explicitly state "claim IDs look like EXP-0035", and the token regex in approvals.py enforces this pattern. Strict validation prevents accepting malformed tokens.

[Answer]:A

## Question 3: Expiry timestamp bounds
The docstring says "the expiry is digits". Should we enforce a reasonable range (e.g., 1-12 digits to represent valid Unix timestamps)?

A. Accept 1-12 digits as stated in the docstring (recommended)
B. Accept any number of digits
C. Also validate the timestamp is in a reasonable range (e.g., after 1970, before year 2100)
D. Other (please describe)

**Why I recommend A:** The docstring and TOKEN_PATTERN regex both specify 1-12 digits (`\d{1,12}`). This prevents absurdly long numbers while accepting all reasonable timestamps.

[Answer]:A

## Question 4: record_decision return value on database errors
If record_decision() encounters a constraint violation (like foreign key failure), should it:

A. Let the exception propagate to the caller (recommended)
B. Return False
C. Return False for specific exceptions, propagate others
D. Other (please describe)

**Why I recommend A:** The docstring doesn't mention error handling, and approvals.py wraps the call in try/except with explicit rollback. The caller owns error handling, and we shouldn't mask database problems.

[Answer]:A

## Question 5: Signature case sensitivity
Should check_token() accept uppercase hexadecimal characters in the signature, or only lowercase?

A. Accept only lowercase as sign() produces (recommended)
B. Accept both uppercase and lowercase
C. Normalize to lowercase before comparing
D. Other (please describe)

**Why I recommend A:** The docstring says "64 lower-case hexadecimal characters" and sign() will produce lowercase. The test validates that sign() output is all lowercase hex. Accepting uppercase would let through tokens not made by our system.

[Answer]:A

## Assumptions

I'm making these assumptions based on the code and tests:

1. **The key is always 32 bytes:** The test uses `KEY = b"k" * 32` and approvals.py generates 32 random bytes. All cryptographic operations assume this length.

2. **Token components contain no dots:** The token format uses dots as separators, so claim_id, decision, and expiry cannot themselves contain dots. The validation patterns enforce this.

3. **Decision is exactly "approve" or "reject":** These are the only two values used throughout approvals.py and tested in test_module5.py. No other decision types exist.

4. **Expiry comparison is at-or-after:** A token is expired when `now >= expires_at`, meaning the expiry second itself is considered expired. This matches the test: `check_token(make_token(..., NOW, KEY), KEY, NOW)[0] == "expired"`.

5. **Empty or None tokens are invalid:** While not explicitly tested, check_token should handle empty strings or None gracefully by returning "invalid".

6. **The claims table structure is fixed:** record_decision() assumes the claims table has columns `status` and `decided_by`, as shown in approvals.py and test_module5.py's database() fixture.

Please review and provide your answers above.
