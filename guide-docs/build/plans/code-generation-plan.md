# Code Generation Plan - Module 1: Gemini API Call

## File: `gemini_client.py`

### Step 1: Add the retry decorator
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the function signature (below the existing `@traceable` decorator)
- This tells tenacity to retry the function up to 3 times total, waiting 1 second, then 2 seconds, then 4 seconds between attempts

### Step 2: Record start time
- [x] At the beginning of the function body, capture the start time using `time.time()` to measure total duration including retries

### Step 3: Create Gemini client
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- The API key comes from the `.env` file via the environment variable

### Step 4: Configure and call Gemini
- [x] Create the configuration object: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- This sends the user's message along with the system instruction that defines the desk's personality

### Step 5: Extract the reply text
- [x] Get the reply text from the response: `reply_text = response.text if hasattr(response, 'text') else ""`
- Some responses might not have text, so we default to an empty string

### Step 6: Extract token counts
- [x] Read the three token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- These are the real counts that Gemini charges for; never estimate them

### Step 7: Calculate duration
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- This includes the time for all retry attempts

### Step 8: Return the structured result
- [x] Return a dict with three keys:
  - `"reply"`: the reply text (or empty string)
  - `"usage_metadata"`: a dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `"duration"`: the total seconds as a float

### Step 9: Handle final failure
- [x] If all 3 retry attempts fail, tenacity will stop retrying and the last exception will propagate
- [x] Wrap the entire implementation in a try-except to catch any exception that makes it past the retries
- [x] In the except block, raise `GeminiAPIError` with a descriptive message like "Gemini API unavailable after 3 attempts"

## Verification After Implementation
- Run `uv run pytest tests/test_module1.py` - all tests should pass
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should return a reply
- Run `uv run check.py` - all checks should pass
