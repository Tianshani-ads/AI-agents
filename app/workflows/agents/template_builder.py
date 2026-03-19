"""
Template Builder Agent node.

Uses an LLM (with tools) to:
  1. Choose a suitable template     → template_chooser_tool
  2. Generate the copy / text       → text_generator_tool
  3. Generate image / video assets  → prompt_to_gen_image_video_tool

Tools available to this agent:
  • text_generator_tool
  • prompt_to_gen_image_video_tool
  • template_chooser_tool

The actual LLM binding is stubbed — replace `_build_llm()` with your real
LLM setup when ready.
"""
from __future__ import annotations

from langchain_core.messages import HumanMessage

from app.workflows.state import WorkflowState
from app.workflows.tools.generation_tools import (
    prompt_to_gen_image_video_tool,
    template_chooser_tool,
    text_generator_tool,
)

# All tools this agent can call (exposed for graph wiring / ToolNode)
TEMPLATE_BUILDER_TOOLS = [
    text_generator_tool,
    prompt_to_gen_image_video_tool,
    template_chooser_tool,
]


def _build_llm():
    """
    Return a tool-bound LLM.
    Replace this stub with your actual LLM initialisation, e.g.:

        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o").bind_tools(TEMPLATE_BUILDER_TOOLS)
    """
    raise NotImplementedError(
        "Plug in your LLM inside _build_llm() in agents/template_builder.py"
    )


def template_builder_agent_node(state: WorkflowState) -> dict:
    """
    Template builder agent node.

    Reads analysis_result from state, calls the LLM (which may invoke
    generation tools), and writes template_data.

    NOTE: LLM call is stubbed — the graph structure / routing is correct.
    """
    print("\n--- [Node: template_builder] ---")
    analysis_result = state.get("analysis_result", {})

    prompt_text = (
        f"Based on the following analysis, choose a template, generate the post "
        f"text, and create any required image or video assets.\n\n"
        f"Analysis: {analysis_result}"
    )

    messages = state.get("messages", []) + [HumanMessage(content=prompt_text)]

    # ── stub: replace with real LLM call ──────────────────────────────────
    # llm = _build_llm()
    # response = llm.invoke(messages)
    
    summary = analysis_result.get("summary", "generic analysis")
    template_data: dict = {
        "template_id": "standard_fb_post_001",
        "text": f"🚀 AI Insight from Scraped Data: {summary} #Automation #AI",
        "media": {"type": "image", "url": "https://example.com/generated_asset.png"},
    }
    print(f"[*] Template built: {template_data['template_id']}")
    # ──────────────────────────────────────────────────────────────────────

    return {
        "messages": messages,
        "template_data": template_data,
    }
