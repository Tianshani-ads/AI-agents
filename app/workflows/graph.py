"""
Main LangGraph workflow graph definition.

Flow (matches the agentic-flow diagram):

  START
    │
    ▼
  resource_scrapper          (plain node)
    │
    ▼
  analyzer_agent             (LLM node with tools: date_tool)
    │   ▲
    │   │  loop-back when checker says "needs_revision"
    ▼   │
  template_builder_agent     (LLM node with tools: text_generator, img/vid gen, template_chooser)
    │
    ▼
  executor                   (plain node — runs / finalises generated assets)
    │
    ▼
  checker_agent              (LLM node with tools: trend_checker, transfer_to_analyzer)
    │
    ├─── "needs_revision" ──► analyzer_agent  (loop back)
    │
    └─── "approved"       ──► post
                                │
                                ▼
                              END
"""
from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from app.workflows.agents.analyzer import analyzer_agent_node
from app.workflows.agents.checker import checker_agent_node
from app.workflows.agents.scraper import resource_scrapper_node
from app.workflows.agents.template_builder import template_builder_agent_node
from app.workflows.state import WorkflowState


# ── plain (non-LLM) nodes ──────────────────────────────────────────────────

def executor_node(state: WorkflowState) -> dict:
    """
    Executor node.

    Takes template_data produced by the template-builder agent and finalises
    / executes the content (e.g. renders a template, combines text + media).

    NOTE: Implementation is a stub — graph structure is correct.
    """
    print("\n--- [Node: executor] ---")
    template_data = state.get("template_data", {})

    # TODO: implement execution logic (render template, combine assets, etc.)
    generated_content: dict = {
        "final_text": template_data.get("text", ""),
        "final_media": template_data.get("media"),
        "template_id": template_data.get("template_id"),
    }

    print(f"[*] Executed template: {generated_content['template_id']}")
    return {"generated_content": generated_content}


def post_node(state: WorkflowState) -> dict:
    """
    Post node.

    Publishes the approved content to the relevant channels.

    NOTE: Implementation is a stub — graph structure is correct.
    """
    print("\n--- [Node: post] ---")
    generated_content = state.get("generated_content", {})

    # TODO: implement actual posting logic
    post_result: dict = {
        "status": "posted",
        "content_preview": str(generated_content)[:200],
    }

    print(f"[*] Post status: {post_result['status']}")
    return {"post_result": post_result}


# ── conditional edge router ────────────────────────────────────────────────

def checker_router(state: WorkflowState) -> str:
    """
    Route from checker_agent based on review_status:
      • "needs_revision" → loop back to analyzer_agent
      • anything else    → proceed to post
    """
    if state.get("review_status") == "needs_revision":
        return "analyzer_agent"
    return "post"


# ── graph construction ─────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """Build and return the compiled LangGraph workflow."""
    builder = StateGraph(WorkflowState)

    # Register nodes
    builder.add_node("resource_scrapper", resource_scrapper_node)
    builder.add_node("analyzer_agent", analyzer_agent_node)
    builder.add_node("template_builder_agent", template_builder_agent_node)
    builder.add_node("executor", executor_node)
    builder.add_node("checker_agent", checker_agent_node)
    builder.add_node("post", post_node)

    # Linear edges
    builder.add_edge(START, "resource_scrapper")
    builder.add_edge("resource_scrapper", "analyzer_agent")
    builder.add_edge("analyzer_agent", "template_builder_agent")
    builder.add_edge("template_builder_agent", "executor")
    builder.add_edge("executor", "checker_agent")

    # Conditional edge from checker_agent
    builder.add_conditional_edges(
        "checker_agent",
        checker_router,
        {
            "analyzer_agent": "analyzer_agent",   # revision loop
            "post": "post",                        # approved → publish
        },
    )

    # Terminal edge
    builder.add_edge("post", END)

    return builder.compile()


# Module-level compiled graph (import this in FastAPI routes / entrypoints)
graph = build_graph()
