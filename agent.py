"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent loop."""
    conversation: list[types.Content]
    tools: list[dict]
    session: ClientSession
    asker_id: str
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def _model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Update counters and tokens
    ai_calls = state["ai_calls"] + 1
    
    # Append the AI step to steps list
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Append model's response to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Extract reply text if present
    reply = result["text"] if result["text"] else state["reply"]
    
    # Accumulate tokens
    input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
    output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
    total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
    
    return {
        **state,
        "conversation": conversation,
        "ai_calls": ai_calls,
        "steps": steps,
        "reply": reply,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
    }


async def _tool_step(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Extract tool calls from the last model response
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Execute each tool call
    calls_and_results = []
    steps = state["steps"]
    tool_results = state["tool_results"]
    
    for tool_call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(
                state["session"],
                tool_call.name,
                dict(tool_call.args),
                state["asker_id"]
            )
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Append tool step
        steps = steps + [tool_step(tool_call.name, result, seconds)]
        
        # Append tool result
        tool_results = tool_results + [{"name": tool_call.name, "data": result}]
        
        # Store for tool_reply
        calls_and_results.append((tool_call, result))
    
    # Create tool reply message and append to conversation
    conversation = state["conversation"] + [tool_reply(calls_and_results)]
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def _route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step: to tools or to end."""
    # Check if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model requested tools
    last_content = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_content.parts)
    
    if has_tool_calls:
        return "tool_step"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools
    tools = await list_tools(session)
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", _model_step)
    graph.add_node("tool_step", _tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add conditional edge from model step
    graph.add_conditional_edges("model_step", _route_after_model)
    
    # Add edge from tool step back to model
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
