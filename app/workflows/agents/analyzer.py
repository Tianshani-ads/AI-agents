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
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from app.workflows.state import WorkflowState
from app.workflows.tools.analysis_tools import date_tool

# Load environment variables
load_dotenv()

# All tools this agent can call (exposed for graph wiring / ToolNode)
ANALYZER_TOOLS = [date_tool]


def _build_llm():
    """
    Return a tool-bound Gemini LLM.
    """
    api_key = os.getenv("google_api_key")
    if not api_key:
        raise ValueError("google_api_key not found in environment variables")
    
    return ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite-preview",
        google_api_key=api_key,
        temperature=0.2
    ).bind_tools(ANALYZER_TOOLS)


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
        "You are an expert social media and marketing analyst. "
        "Your task is to analyze the following scraped data from a Facebook page or website.\n\n"
        "Please provide a comprehensive analysis covering:\n"
        "1. **Page Context**: What is this page about? What is its primary mission or purpose?\n"
        "2. **Niche Identification**: Identify the specific niche this page operates in (e.g., Luxury Fashion, Tech Gadgets, Health & Wellness).\n"
        "3. **Style Analysis**: Analyze the visual and messaging style. What is the tone (e.g., professional, playful, aggressive, elegant)? "
        "How do they present their content?\n"
        "4. **Product Information**: Extract details about any products or services mentioned. Include names, features, and pricing if available.\n"
        "5. **Audience Engagement**: Based on the posts, who is the target audience?\n\n"
        f"Scraped data: {scraped_data}\n\n"
        "Return your analysis in a structured format with clear headings."
    )
    if feedback:
        prompt_text += f"\n\nChecker feedback (revision #{revision_count}): {feedback}"

    from langchain_core.messages import HumanMessage
    messages = state.get("messages", []) + [HumanMessage(content=prompt_text)]

    # ── stub: replace with real LLM call ──────────────────────────────────
    llm = _build_llm()
    response = llm.invoke(messages)
    
    analysis_result: dict = {
        "summary": response.content,
        "revision": revision_count,
        "status": "ready"
    }
    print(f"[*] Analysis complete: {response.content[:100]}...")
    # ──────────────────────────────────────────────────────────────────────

    return {
        "messages": messages,
        "analysis_result": analysis_result,
    }
