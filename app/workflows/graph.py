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
from langgraph.checkpoint.memory import MemorySaver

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
    return {"post_result": post_result, "last_node": "post"}


def human_review_node(state: WorkflowState) -> dict:
    """
    Human review node.
    This node serves as an interrupt point.
    It doesn't do much on its own, but the graph will stop here
    to wait for 'user_approval' and 'user_feedback' in the state.
    """
    print(f"\n--- [Node: human_review] (Reviewing: {state.get('last_node')}) ---")
    return {}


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


def human_review_router(state: WorkflowState) -> str:
    """
    Route from human_review based on user_approval:
      • Approved (True) -> Go to the next logical node.
      • Needs change (False) -> Go back to the 'last_node'.
    """
    approved = state.get("user_approval", False)
    last_node = state.get("last_node")

    if not approved:
        print(f" [!] User requested changes for {last_node}. Repeating node.")
        return last_node

    # Define the "next" node mapping
    next_node_map = {
        "resource_scrapper": "analyzer_agent",
        "analyzer_agent": "template_builder_agent",
        "template_builder_agent": "executor",
        "executor": "checker_agent",
        "checker_agent": "post",
        "post": END
    }

    next_node = next_node_map.get(last_node, END)
    print(f" [+] User approved {last_node}. Proceeding to {next_node}.")
    return next_node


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
    builder.add_node("human_review", human_review_node)

    # Linear edges (now routing through human_review)
    builder.add_edge(START, "resource_scrapper")
    
    # After each worker node, go to human_review
    builder.add_edge("resource_scrapper", "human_review")
    builder.add_edge("analyzer_agent", "human_review")
    builder.add_edge("template_builder_agent", "human_review")
    builder.add_edge("executor", "human_review")
    # checker_agent already has complex routing, but we'll add human review before it finishes its logic or after?
    # User said "after EACH node". So even after checker_agent.
    builder.add_edge("checker_agent", "human_review")

    # The human_review node routes back or forward
    builder.add_conditional_edges(
        "human_review",
        human_review_router,
        {
            "resource_scrapper": "resource_scrapper",
            "analyzer_agent": "analyzer_agent",
            "template_builder_agent": "template_builder_agent",
            "executor": "executor",
            "checker_agent": "checker_agent",
            "post": "post",
            END: END
        }
    )

    # Terminal edge
    builder.add_edge("post", END)

    # Persistence
    checkpointer = MemorySaver()

    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_review"]
    )


# Module-level compiled graph (import this in FastAPI routes / entrypoints)
graph = build_graph()
