# Execution Plan - Module 1: Gemini API Call

## Overview
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`. This is the single piece that connects FinnacleDesk to Google's Gemini AI. The function will make API calls with retry logic and return structured results with token counts.

## Files to Change

### 1. `gemini_client.py` - Add implementation to `call_gemini()`
**Current state:** Function signature and docstring exist; body raises `NotImplementedError`.

**Changes:**
- Add a tenacity retry decorator above the function (below the existing `@traceable`)
- Implement the function body to:
  - Track start time for duration measurement
  - Create Gemini client with API key from environment
  - Call `generate_content()` with the specified parameters
  - Extract reply text and token counts from response
  - Calculate and return duration
  - Handle the case where response has no text (return empty string)
- Catch exceptions and let tenacity handle retries
- After 3 failed attempts, raise `GeminiAPIError`

**Lines affected:** Lines 29-45 (the body of `call_gemini()`)

## Tests to Run

### Unit Tests
- `uv run pytest tests/test_module1.py` - All 7 tests must pass (live test will be skipped)
  - Tests verify: response structure, token counts, parameter passing, duration tracking, retry on failure, 3-attempt limit

### Integration Tests
- `uv run ask.py "What is FinnacleDesk?" --as E012` - Must return a reply with real token counts > 0
- `uv run check.py` - All 7 checks must pass, including the Gemini API check

### Manual Test (optional, for learning)
- Start the server: `uv run uvicorn main:app --host 127.0.0.1 --port 8000`
- Open browser to `http://127.0.0.1:8000`
- Send a test message, verify reply appears with token counts below it

## What We Will Not Do

- **No changes to locked files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain exactly as they are
- **No new error types:** Use the existing `GeminiAPIError` class
- **No conversation history handling:** Module 1 sends only the current message; history support comes in Module 3
- **No image handling:** `handler.py` already rejects images; Module 1 handles text only
- **No logging changes:** Keep the existing logging configuration
- **No additional retry configuration:** Use exactly the specified tenacity settings
- **No token estimation:** Always read real counts from Gemini's response
- **No validation of system_instruction content:** Pass it through as-is to Gemini

## Success Criteria
This plan is complete when:
1. `gemini_client.py` is the only application file modified
2. All tests pass
3. `check.py` validation passes
4. The CLI tool returns real responses with token counts
