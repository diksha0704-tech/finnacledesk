# Requirements: Module 3b - Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses tools (search_handbook, get_my_expense_claims) to answer employee questions, with a guard that enforces privacy by refusing questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard blocks questions about other employees
The guard checks the message text for staff IDs (pattern: E followed by 3 digits, case insensitive). If the message names any staff ID other than the asker's own, the guard returns a refusal dict with a title and reason. Otherwise it returns None and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason keys. `guard.refusal_for("Show me my claims", "E017")` returns None. `guard.refusal_for("Show me E017's claims", "E017")` returns None (asker's own ID is allowed).

### FR2: Agent loops between model and tools, up to 4 AI calls
The agent is a LangGraph StateGraph with two nodes (model step, tool step) and a routing edge. The model step calls the AI model; if it requests tools and fewer than 4 AI calls have been made, the edge routes to the tool step. The tool step calls the requested tools and routes back to the model step. The edge routes to END when the model gives a text answer or when 4 AI calls have been made.

**Test:** A message that needs one tool call makes 2 AI calls (ask for tool, then answer). A model that always asks for tools stops after exactly 4 AI calls. The test `test_the_agent_stops_after_four_ai_calls` confirms this by using a fake model that never stops.

### FR3: State changes only in nodes, not edges
LangGraph ignores state changed by an edge function. The routing edge only returns a string ("tool_step", "model_step", or END constant). All updates to reply, steps, ai_calls, tokens and tool_results happen inside the node functions.

**Test:** The agent returns a reply. If the reply is empty, the test `test_the_agent_calls_the_tool_then_answers` fails with a hint about edges vs nodes.

### FR4: Steps returned in order
The returned steps list shows what happened in the order it happened: AI call 1, tool call, AI call 2, etc. Each AI step uses `model_tools.ai_step(number, result)` and each tool step uses `model_tools.tool_step(name, result, seconds)`.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that a one-tool conversation returns steps with kinds `["ai", "tool", "ai"]`.

### FR5: Usage metadata accumulated
The agent sums input_tokens, output_tokens and total_tokens across all AI calls and returns them along with the ai_calls count.

**Test:** `test_the_tokens_are_added_up` checks that two AI calls (each with 100 input, 20 output, 120 total from the fake model) return totals of 200, 40, 240.

### FR6: Tool results stored for citations
Each tool call's result is stored as `{"name": tool_name, "data": result}` in a tool_results list. handler.py reads this to extract handbook citations. Store both successful results and errors (errors as the exception object).

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that tool_results contains get_my_expense_claims data with claim_id EXP-0033.

## Guardrails

### GR1: Privacy enforced in code before AI
A message naming another employee's staff ID is refused before any AI call or tool call. The guard uses a regex to find staff IDs (E + 3 digits, case insensitive) and compares each found ID to the asker's ID. This is enforced in code, not in the model's prompt, so it cannot be bypassed by prompt injection.

**Code enforcement:** The guard runs in handler.py before `run_with_mcp(agent.answer)`, so a refused message never reaches the model or tools. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the fake model's call count stays at 0 for a refused message.

### GR2: Agent stops after 4 AI calls
The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where MAX_AI_CALLS is 4) before routing to the model step again. If 4 calls have been made, the edge routes to END even if the model hasn't given a final answer. This prevents a confused model from looping and running up API costs.

**Code enforcement:** The conditional edge's logic includes the ai_calls check as an AND condition with the tool_calls check. The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times and confirms the agent stops at 4.

## How Requirements Are Tested

| Requirement | Test |
|-------------|------|
| FR1: Guard blocks other employees | `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own` |
| FR2: Agent loops up to 4 calls | `test_the_agent_calls_the_tool_then_answers` and `test_the_agent_stops_after_four_ai_calls` |
| FR3: State changes in nodes | `test_the_agent_calls_the_tool_then_answers` checks for a reply |
| FR4: Steps in order | `test_the_steps_are_in_the_order_they_happened` |
| FR5: Tokens accumulated | `test_the_tokens_are_added_up` |
| FR6: Tool results stored | `test_the_agent_calls_the_tool_then_answers` checks tool_results |
| GR1: Privacy in code | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` |
| GR2: 4-call limit in code | `test_the_agent_stops_after_four_ai_calls` |

Additional integration test: `test_two_messages_in_a_row_through_the_chat_page` ensures that two messages through the FastAPI route both work correctly with separate MCP sessions.

Success criteria checks (from module prompt): ask.py commands test the guard refusal, handbook citation (FIN-001), and expense claim lookup (EXP-0033). check.py validates code style and type hints.
