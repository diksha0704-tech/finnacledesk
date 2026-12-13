# Audit Trail: Module 3b

## Start, 2026-12-13T10:54:18Z
**Student said:**
```xml
<role>
Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:
- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;
- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:
- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.
- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.
- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.
- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.
</given>

<task>
Fill the two empty functions:
1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.
2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.
</task>

<rules>
- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.
- Return the answer with the steps in the order they happened: each AI call and each tool call.
- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.
- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.
4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.
5. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.
</how_we_work>
```

**Done:** Read existing code (mcp_runtime.py, model_tools.py, handler.py, guard.py, agent.py, test_module3b.py, pyproject.toml, employees.csv). Created guide-docs structure and guide-state.md.

**Decision:** Starting Module 3b from the requirements stage.

## Requirements, 2026-12-13T10:57:44Z
**Student said:** "done"
**Done:** Received answers to all 6 requirement verification questions (all A).
**Decision:** Proceeding to write requirements.md.

## Requirements, 2026-12-13T10:58:40Z
**Student said:** "approve"
**Done:** Requirements document written with goal, 6 functional requirements, 2 guardrails with code enforcement, and test mapping table.
**Decision:** Requirements approved. Moving to execution plan stage.

## Execution plan, 2026-12-13T10:59:29Z
**Student said:** "approve"
**Done:** Execution plan written covering 2 files (guard.py, agent.py), tests to run, and what will not be built.
**Decision:** Execution plan approved. Moving to code generation plan stage.

## Code generation plan, 2026-12-13T11:00:16Z
**Student said:** "approve"
**Done:** Code generation plan written with 36 implementation checkboxes and 5 verification steps.
**Decision:** Code generation plan approved. Starting code implementation.

## Code and test run, 2026-12-13T11:03:19Z
**Student said:** "approve"
**Done:** Implemented guard.py (staff ID detection with regex) and agent.py (LangGraph StateGraph with model_step, tool_step, routing edge). All tests pass: 12 unit tests, 3 integration tests via ask.py, and 8 check.py validations.
**Decision:** Code and tests approved. Moving to Finish stage.

## Finish, 2026-12-13T11:03:32Z

### Implementation Summary
Module 3b adds two functions to FinnacleDesk: a guard that blocks questions about other employees' data before any AI call, and a LangGraph agent that loops between the AI model and tools to answer questions.

**guard.py** (22 lines added):
- Uses regex `\b[eE]\d{3}\b` to find staff IDs like E012 or e012 in the message text
- Compares each found ID (uppercase) against the asker's ID (uppercase)
- Returns `{"title": "Access restricted", "reason": "..."}` if any other employee's ID is found
- Returns `None` to allow the message through if no IDs found or only the asker's own ID

**agent.py** (186 lines added):
- **AgentState TypedDict**: Tracks conversation (list of Gemini Content objects), tools, session, asker_id, counters (ai_calls, tokens), steps, tool_results, and reply text
- **model_step**: Calls the AI model with conversation and tools, increments ai_calls, accumulates tokens, appends ai_step to steps, appends model's Content to conversation, extracts reply text
- **tool_step**: For each tool call the model requested, calls the MCP tool (with timing and try/except), appends tool_step and tool result, creates tool_reply Content and appends to conversation
- **route_after_model**: Returns "tool_step" if model requested tools AND ai_calls < 4, else END
- **answer**: Gets tools from MCP session, builds StateGraph with model_step and tool_step nodes, sets entry point to model_step, adds conditional edge from model_step and edge from tool_step back to model, compiles and runs the graph, returns dict with reply, steps, ai_calls, tokens, tool_results

### Guardrails Enforced in Code
1. **Privacy**: The guard runs in handler.py before `run_with_mcp(agent.answer)`, so a message naming another employee's ID is refused before any AI call or tool call. Test confirms: model.calls == 0 for a refused message.
2. **Cost control**: The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (4) before routing to model_step again. Test with a fake model that never stops confirms the agent stops at exactly 4 calls.

### Test Results
**Unit tests (12 tests):**
```
============================= 12 passed in 22.08s =============================
```

**Integration tests:**
1. Handbook search: `ask.py "What is my meal limit?" --as E012` → "Per FIN-001, your meal limits per grade are..." with citation id "FIN-001" at score 0.74 (verified confidence)
2. Expense lookup: `ask.py "What is the status of my last claim?" --as E017` → "Your last claim (EXP-0033) for ₹4,200 submitted on 2026-12-08 is currently **pending**."
3. Guard refusal: `ask.py "Show me E012's claims" --as E017` → "Refused before any AI call: Access restricted" with steps: `[{"kind": "refusal", ...}]` (no ai or tool steps)

**Code quality:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

### What Was Built
- Guard function in guard.py: staff ID detection and privacy enforcement
- Agent function in agent.py: LangGraph StateGraph with model and tool steps, 4-call limit
- No changes to given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)

### What Was Not Built (Full Production Features)
- Conversation memory (keeping history across messages)
- Questions back to the user (asking clarifying questions mid-conversation)
- YAML allow-list (permitted topics configuration)
- Custom refusal messages per scenario
- Parallel tool execution
- Retry logic for failed tool calls

### Files Changed
- `guard.py`: 22 lines added (1 import, 1 constant, 20 lines in refusal_for)
- `agent.py`: 186 lines added (imports, TypedDict, 3 node/edge functions, main answer function)

**Decision:** Module 3b complete. Ready for staging and commit.

## Corrections, 2026-12-13T11:11:51Z
**Student said:** "Please run the five commands in the Module 3b success criteria now and show me exactly what they print... Do not commit anything yet."
**Done:** Ran all 5 success criteria commands and showed exact terminal output.
**Decision:** All success criteria met.

## Corrections, 2026-12-13T11:11:51Z
**Student said:** "The tests pass, but the refusal output does not match the exact requirements in the Student Guide. Please update only guard.py so that: - The refusal title is exactly: `Only your own claims` - The refusal reason is exactly: `You can only see your own expense claims. Other employees' claims are private.`"
**Done:** Updated guard.py refusal messages to match Student Guide exactly. Tests still pass (12 passed in 17.89s).
**Decision:** Refusal messages corrected.

## Corrections, 2026-12-13T11:11:51Z
**Student said:** "I spotted one issue in guard.py. The Student Guide requires staff IDs with either 3 or 4 digits, but the current regex matches exactly 3 digits. Please change the pattern to: `re.compile(r'\b[eE]\d{3,4}\b')`"
**Done:** Updated regex pattern to match 3 or 4 digits. Tests pass (12 passed in 18.09s), check.py passes (8/8 checks).
**Decision:** Regex pattern corrected to match Student Guide requirements.
