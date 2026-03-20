"""
Checker Agent node.

Reviews the generated content and decides one of two paths:
  • "approved"        → proceed to the post node
  • "needs_revision"  → loop back to the analyzer agent

Tools available to this agent:
  • trend_checker_tool
  • transfer_to_analyzer_agent  (signals a revision loop)

The routing decision is made by `checker_router` in graph.py, which reads
state.review_status set by this node.
"""
from __future__ import annotations

from langchain_core.messages import HumanMessage

from app.workflows.state import WorkflowState
from app.workflows.tools.analysis_tools import (
    transfer_to_analyzer_agent,
    trend_checker_tool,
)

# All tools this agent can call (exposed for graph wiring / ToolNode)
CHECKER_TOOLS = [trend_checker_tool, transfer_to_analyzer_agent]

# Maximum number of revision loops before forcing approval
MAX_REVISIONS = 3


def _build_llm():
    """
    Return a tool-bound LLM.
    Replace this stub with your real LLM initialisation, e.g.:

        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o").bind_tools(CHECKER_TOOLS)
    """
    raise NotImplementedError(
        "Plug in your LLM inside _build_llm() in agents/checker.py"
    )


def checker_agent_node(state: WorkflowState) -> dict:
    """
    Checker agent node.

    Reads generated_content + template_data from state.
    Sets review_status to "approved" or "needs_revision" and, when
    requesting a revision, also populates checker_feedback.

    NOTE: LLM call is stubbed — the graph routing logic is correct.
    """
    print("\n--- [Node: checker_agent] ---")
    generated_content = state.get("generated_content", {})
    revision_count = state.get("revision_count", 0)

    prompt_text = (
        f"Review the following generated content. "
        f"Decide if it is ready to post or needs revision.\n\n"
        f"Content: {generated_content}"
    )

    messages = state.get("messages", []) + [HumanMessage(content=prompt_text)]

    # ── stub: replace with real LLM call ──────────────────────────────────
    # llm = _build_llm()
    # response = llm.invoke(messages)
    #
    # For now, always approve so the graph can be exercised end-to-end.
    review_status = "approved"
    checker_feedback = ""
    # ──────────────────────────────────────────────────────────────────────

    # Safety valve: force approval after too many loops
    if revision_count >= MAX_REVISIONS:
        review_status = "approved"
        checker_feedback = ""

    print(f"[*] Review status: {review_status}")
    return {
        "messages": messages,
        "review_status": review_status,
        "checker_feedback": checker_feedback,
        "revision_count": revision_count + (1 if review_status == "needs_revision" else 0),
        "last_node": "checker_agent",
    }
