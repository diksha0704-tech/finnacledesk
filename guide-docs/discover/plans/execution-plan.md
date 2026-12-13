# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py` - Add staff ID detection and refusal logic
**Current state:** Empty function that raises NotImplementedError.

**Changes:**
- Use regex `r'\b[eE]\d{3}\b'` to find all staff IDs in the message text
- Compare each found ID (case insensitive) against the asker's ID
- If any found ID differs from the asker's ID, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

**Why this order:** The guard must be complete before the agent, because handler.py calls the guard first.

### 2. `agent.py` - Implement LangGraph agent with model and tool steps
**Current state:** Empty function that raises NotImplementedError.

**Changes:**
- Define a TypedDict or dict for state: conversation (list), ai_calls (int), steps (list), tool_results (list), reply (str), input_tokens, output_tokens, total_tokens (all int)
- Create `model_step(state)` node: calls `call_model()`, appends the AI step, updates tokens, increments ai_calls, appends model's Content to conversation, extracts reply text
- Create `tool_step(state)` node: for each tool call, calls `call_tool()` with timing, appends tool step and tool result, creates tool_reply Content and appends to conversation
- Create `route_after_model(state)` edge: returns "tool_step" if tool_calls exist and ai_calls < 4, else END
- Build StateGraph: START → model_step, model_step → (conditional) → tool_step or END, tool_step → model_step
- Compile and run with initial state containing the user's message
- Return dict with reply, steps, ai_calls, tokens and tool_results

**Why this order:** The agent depends on the guard being done conceptually, but can be written in parallel. I'll write it after the guard to follow the execution flow.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3b.py` - all 8 tests must pass
2. **Integration test via ask.py:**
   - Handbook search: `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001
   - Expense claim lookup: `uv run ask.py "What is the status of my last claim?" --as E017` should mention EXP-0033
   - Guard refusal: `uv run ask.py "Show me E012's claims" --as E017` should refuse with no AI or tool calls
3. **Code quality:** `uv run check.py` must pass all checks

## What Will Not Be Done

The following are mentioned in the module context as "in the full build" but are explicitly excluded from this module:
- Conversation memory (keeping history across messages)
- Questions back to the user (asking clarifying questions)
- YAML allow-list (permitted topics configuration)
- Custom refusal messages per scenario
- Parallel tool execution
- Retry logic for failed tool calls

These are intentionally left for the full production build that the facilitator demonstrates.
