"""
Analyzer Agent node.

Uses an LLM (with tools) to analyse the scraped data and produce a
structured analysis result.  When the checker agent requests a revision,
this node is re-entered with feedback in state.checker_feedback.

Tools available to this agent:
  • date_tool  (from tools/analysis_tools.py)

The actual LLM binding is stubbed — replace `_build_llm()` with your real
LLM setup when ready.
"""
from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage

from app.workflows.state import WorkflowState
from app.workflows.tools.analysis_tools import date_tool

# All tools this agent can call (exposed for graph wiring / ToolNode)
ANALYZER_TOOLS = [date_tool]


def _build_llm():
    """
    Return a tool-bound LLM.
    Replace this stub with your actual LLM initialisation, e.g.:

        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o").bind_tools(ANALYZER_TOOLS)
    """
    raise NotImplementedError(
        "Plug in your LLM inside _build_llm() in agents/analyzer.py"
    )


def analyzer_agent_node(state: WorkflowState) -> dict:
    """
    Analyzer agent node.

    Reads scraped_data (and optional checker_feedback from a previous
    review loop) from state, calls the LLM, and writes analysis_result.

    NOTE: LLM call is stubbed — the graph structure / routing is correct.
    """
    print("\n--- [Node: analyzer_agent] ---")
    scraped_data = state.get("scraped_data", {})
    feedback = state.get("checker_feedback", "")
    revision_count = state.get("revision_count", 0)

    # Build the prompt message
    prompt_text = (
        f"Analyse the following scraped data and produce a structured analysis.\n\n"
        f"Scraped data: {scraped_data}"
    )
    if feedback:
        prompt_text += f"\n\nChecker feedback (revision #{revision_count}): {feedback}"

    messages = state.get("messages", []) + [HumanMessage(content=prompt_text)]

    # ── stub: replace with real LLM call ──────────────────────────────────
    # llm = _build_llm()
    # response: AIMessage = llm.invoke(messages)
    
    # "Giving like for now" - a slightly smarter mock
    fb_results = scraped_data.get("fb", [])
    if fb_results and isinstance(fb_results, list):
        page_name = fb_results[0].get("page_name", "Unknown")
        post_count = fb_results[0].get("posts_count", 0)
        summary = f"Analyzed Facebook page '{page_name}'. Found {post_count} recent posts. Trending topics include the page's core content and recent updates."
    else:
        summary = "No significant data found to analyze."
        
    analysis_result: dict = {
        "summary": summary,
        "revision": revision_count,
        "status": "ready"
    }
    print(f"[*] Analysis complete: {summary}")
    # ──────────────────────────────────────────────────────────────────────

    return {
        "messages": messages,
        "analysis_result": analysis_result,
    }
