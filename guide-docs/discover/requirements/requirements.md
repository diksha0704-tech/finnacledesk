# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send messages to Google's Gemini AI model and return the response with accurate token usage counts. The function must handle transient failures with retry logic and report timing information for cost tracking.

## Functional Requirements

### FR1: Send message to Gemini
The function creates a Gemini client using the API key from the `GEMINI_API_KEY` environment variable and calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the predefined "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `tests/test_module1.py::test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Return response with real token counts
The function extracts Gemini's reply text and reads three token counts from `response.usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`
- `total_token_count` → returned as `total_tokens`

Returns a dict: `{"reply": <text>, "usage_metadata": {<tokens>}, "duration": <seconds>}`. Empty responses return `""` for reply but include valid token counts.

**Test:** `tests/test_module1.py::test_it_returns_the_real_token_counts` checks that the exact counts from the response are returned, never estimated.

### FR3: Retry transient failures
When a call fails (network error, rate limit, server overload), the function retries automatically using tenacity's retry decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s before retries

After 3 failed attempts, raise `GeminiAPIError` with a brief message describing the failure.

**Test:** `tests/test_module1.py::test_a_failure_is_retried` verifies a single failure triggers a retry, and `test_it_gives_up_after_three_attempts` confirms it stops after 3 attempts.

### FR4: Measure total duration
The function tracks time from start to finish (including all retries) and returns the duration in seconds as a float or int.

**Test:** `tests/test_module1.py::test_it_reports_how_long_the_call_took` checks that a valid duration is returned.

## Guardrails

### GR1: API key security
The API key is read from `.env` via `os.getenv("GEMINI_API_KEY")` only. The key is never logged, printed to console, or written to any file. The existing key-check command in the workflow will verify no keys appear in staged files.

**Enforcement:** Code review during Build phase; automated check at Finish using `git diff --cached --name-only | xargs grep` for key patterns.

### GR2: Preserve tracing infrastructure
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. This decorator sends each call's metadata to LangSmith for cost tracking and monitoring. The returned dict's `usage_metadata` field provides the token data LangSmith needs.

**Enforcement:** Code generation plan explicitly lists keeping the `@traceable` line; checklist verification confirms it.

### GR3: No changes to locked files
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) are locked and must not be modified. Only `gemini_client.py` changes (specifically, only the body of `call_gemini()`).

**Enforcement:** Execution plan lists only `gemini_client.py` as changing; version control will show only this file modified.

## Testing Strategy

**Unit tests** (`tests/test_module1.py`): Use a fake Gemini client to test retry logic, token extraction, parameter passing, and error handling without requiring a real API key. Run with `uv run pytest tests/test_module1.py`.

**Integration test** (`uv run ask.py`): Send a real message through the CLI to verify the full flow works with the actual Gemini API and returns real token counts.

**System validation** (`uv run check.py`): Confirm all endpoints work, Gemini responds, and LangSmith tracing is configured.

## Success Criteria
1. All tests in `tests/test_module1.py` pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with token counts > 0
3. `uv run check.py` passes all checks
