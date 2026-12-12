# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (network error, rate limit, server busy), which errors should trigger a retry?

A. Only HTTP 503 (Service Unavailable) errors  
B. Only errors from the google.genai library (any RuntimeError or similar exceptions)  
C. All exceptions except authentication errors (401) **[Recommended]**  
D. Only explicitly listed error types  
E. Other (please describe)

**Why C is recommended:** A retry strategy should be forgiving and handle transient failures (network issues, temporary overload, timeouts) but not waste attempts on permanent failures like bad authentication. Catching most exceptions while letting authentication errors fail fast is the safest approach for a learning module.

[Answer]:

---

## Question 2: Empty response handling
If Gemini returns a response with no text (empty string), how should `call_gemini()` handle it?

A. Raise GeminiAPIError because it's an invalid response  
B. Return an empty reply ("") with the token counts **[Recommended]**  
C. Retry the call, treating it as a failure  
D. Return a default message like "No response available"  
E. Other (please describe)

**Why B is recommended:** An empty response isn't necessarily an error—Gemini successfully processed the request and returned metadata with token counts. The handler layer can decide how to present this to the user. Keeping the layers separate is cleaner.

[Answer]:

---

## Question 3: Retry wait timing
The rules specify exponential backoff with `multiplier=1, min=1, max=4`. Should we apply this to all retry attempts?

A. Yes, use tenacity's wait_exponential exactly as specified **[Recommended]**  
B. Use a simpler fixed 2-second wait between attempts  
C. Start with 1 second, then 2, then 4 seconds  
D. Use tenacity's default wait settings  
E. Other (please describe)

**Why A is recommended:** The module prompt explicitly specifies the tenacity settings to use. Following the specification exactly ensures the student learns the library correctly and passes the tests.

[Answer]:

---

## Assumptions

1. **API key validation**: We assume the API key in `.env` is valid when present. The function doesn't validate the key format; authentication errors from Gemini will fail fast (no retry).

2. **Response structure**: We assume Gemini's response object has a `.text` attribute for the reply and a `.usage_metadata` object with `prompt_token_count`, `candidates_token_count`, and `total_token_count` as integers.

3. **System instruction format**: We assume the system instruction is passed as a simple string to `GenerateContentConfig(system_instruction=...)` and that this is the correct API for the google-genai library version in `pyproject.toml`.

4. **Duration measurement**: We'll measure the full duration including all retry attempts (time from function start to successful response or final failure).

5. **LangSmith tracing**: We assume the `@traceable` decorator will automatically capture the returned dict and send the usage_metadata to LangSmith without additional code in the function body.
