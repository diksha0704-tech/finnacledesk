# Requirement Verification Questions: Module 3b

## Questions

### 1. Staff ID pattern matching
The task mentions staff IDs like E012 or e012. Should the guard match:
- A. Only the exact pattern: letter E (case insensitive) followed by exactly 3 digits
- B. Any pattern like E012, EMP012, EMPLOYEE012
- C. Any word starting with E followed by digits
- D. Other (please describe)

**Recommended:** A
**Why:** The examples show E012/e012, and the employee data uses this exact format.

[Answer]:A

### 2. Multiple staff IDs in one message
If a message contains "Compare E012's claims with E017's claims" and E017 is asking:
- A. Refuse it (it mentions another employee)
- B. Allow it (it also mentions their own ID)
- C. Allow it only if their own ID comes first
- D. Other (please describe)

**Recommended:** A
**Why:** The guardrail says "names a staff ID other than the asker's", so any mention of another ID should be refused.

[Answer]:A

### 3. Reply when agent hits the 4-call limit
When the agent reaches 4 AI calls without getting a final text answer:
- A. Return empty string "" for reply
- B. Return a message like "I couldn't complete that request"
- C. Return whatever text the model gave in the 4th call, even if it's empty
- D. Other (please describe)

**Recommended:** A
**Why:** The test expects `result["reply"]` and handler.py shows it falls back to FINANCE_TEAM_REPLY if the reply is empty or missing.

[Answer]:A

### 4. Tool results storage
For the tool_results list that handler.py reads for citations:
- A. Store each tool call result as {"name": tool_name, "data": result}
- B. Store only successful tool calls
- C. Store both successful and failed tool calls
- D. Other (please describe)

**Recommended:** A (store all tool calls, successful or failed)
**Why:** The test shows tool_results contain name and data; handler.py filters for search_handbook and checks isinstance(data, list), so it handles errors gracefully.

[Answer]:A

### 5. LangGraph state structure
The state dict for the LangGraph should track:
- A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), reply (str), tokens (dict)
- B. Only messages and ai_calls
- C. Only what's needed for the routing edge
- D. Other (please describe)

**Recommended:** A
**Why:** The return dict from answer() needs reply, steps, ai_calls, tokens and tool_results, so the state must accumulate all of these through the loop.

[Answer]:A

### 6. Routing after tool calls
After the tool step runs and calls back to the model:
- A. The edge checks ai_calls and tool_calls to decide: continue if ai_calls < 4 and model wants tools, else END
- B. Always go back to model step, let model step decide to end
- C. End immediately after any tool call
- D. Other (please describe)

**Recommended:** A
**Why:** The routing edge needs to enforce the 4-call limit and check if the model is asking for more tools or has given a final answer.

[Answer]:A

## Assumptions

1. **Staff ID format:** Staff IDs follow the pattern E (case insensitive) + exactly 3 digits (E012, e012). No other patterns need to be matched.

2. **Guard refusal wording:** The refusal title and reason should be clear and professional, explaining that employees can only ask about their own information for privacy reasons.

3. **Tool execution order:** When the model requests multiple tools in one response, they are called sequentially (not in parallel) and all results are batched into one tool_reply message back to the model.

4. **State immutability in edges:** LangGraph's routing edge (the conditional edge) must ONLY return a string indicating the next node. Any state changes in the edge function are ignored by LangGraph, so all state updates happen in the node functions.

5. **Token counting:** Input and output tokens are summed across all AI calls in the conversation to give the total usage.

6. **Empty tool calls:** If the model's response has tool_calls but they're empty (edge case), treat it as no tool calls and end the conversation.
