# Code Generation Plan: Module 3b

## guard.py

- [x] Import `re` module for regex matching
- [x] Define the staff ID regex pattern: `r'\b[eE]\d{3}\b'` (matches E012, e012, etc.)
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall()` to extract all staff IDs from the message text
  - [x] Convert asker_id to uppercase for comparison
  - [x] For each found ID, convert to uppercase and compare with asker's ID
  - [x] If any found ID differs from asker's ID, return `{"title": "Access restricted", "reason": "You can only ask about your own expense claims and information."}`
  - [x] If no other IDs found, return `None`

## agent.py

- [x] Import required types: `time` for timing, `END` from langgraph.graph, `StateGraph` from langgraph.graph
- [x] Import types from google.genai
- [x] Import model_tools functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define TypedDict `AgentState` with keys: conversation, ai_calls, steps, tool_results, reply, input_tokens, output_tokens, total_tokens
- [x] Create `model_step(state: AgentState) -> AgentState` function:
  - [x] Extract conversation from state
  - [x] Call `call_model(conversation, tools)` and await it
  - [x] Increment ai_calls counter
  - [x] Add input/output/total tokens to running totals
  - [x] Append `ai_step(ai_calls, result)` to steps
  - [x] Append the model's Content to conversation
  - [x] If result has text, store it as reply
  - [x] Return updated state
- [x] Create `tool_step(state: AgentState) -> AgentState` function:
  - [x] Extract tool_calls from the last model response in conversation
  - [x] For each tool call:
    - [x] Record start time
    - [x] Call `call_tool(session, name, args, asker_id)` wrapped in try/except
    - [x] Record elapsed time
    - [x] Append `tool_step(name, result_or_error, seconds)` to steps
    - [x] Append `{"name": name, "data": result_or_error}` to tool_results
  - [x] Create tool_reply Content with all call/result pairs
  - [x] Append tool_reply to conversation
  - [x] Return updated state
- [x] Create `route_after_model(state: AgentState) -> str` function:
  - [x] Extract the last Content from conversation
  - [x] Check if it has tool_calls (function_call parts)
  - [x] Return "tool_step" if tool_calls exist and ai_calls < MAX_AI_CALLS, else return END
- [x] In `answer(session, text, asker_id)`:
  - [x] Get tools list with `await list_tools(session)`
  - [x] Create initial state with user message Content, counters at 0, empty lists
  - [x] Build StateGraph with AgentState type
  - [x] Add "model_step" node
  - [x] Add "tool_step" node
  - [x] Set entry point to "model_step"
  - [x] Add conditional edge from "model_step" using route_after_model
  - [x] Add edge from "tool_step" to "model_step"
  - [x] Store session and asker_id in a closure or pass them through state
  - [x] Compile the graph
  - [x] Invoke with initial state
  - [x] Extract final state
  - [x] Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Verification Steps

- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 appears
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 appears
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and confirm all checks pass
