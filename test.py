"""
test.py — dry-run the agentic workflow without a real LLM.

Builds the LangGraph graph directly using mock node functions so the
full flow can be exercised without API keys.

Run from Tianshani-back/:
    python test.py
"""
import asyncio

from langgraph.graph import END, START, StateGraph

# Import the real helper nodes & router from graph.py
from app.workflows.graph import checker_router, executor_node, post_node
from app.workflows.state import WorkflowState


# ── mock node functions (replace real LLM-backed nodes) ───────────────────

def mock_resource_scrapper(state: WorkflowState) -> dict:
    print("[resource_scrapper] scraping sources...")
    return {
        "scraped_data": {
            "fb": {"posts": ["post1", "post2"]},
            "instagram": {"posts": ["img1"]},
            "website": {"content": "Home page text"},
            "trends": {"trending": ["AI", "LangGraph"]},
        }
    }


def mock_analyzer_agent(state: WorkflowState) -> dict:
    revision = state.get("revision_count", 0)
    feedback = state.get("checker_feedback", "")
    print(f"[analyzer_agent] analysing... (revision={revision}, feedback={repr(feedback)})")
    return {
        "analysis_result": {
            "summary": "Trending topic: AI & LangGraph",
            "tone": "informative",
            "revision": revision,
        }
    }


def mock_template_builder_agent(state: WorkflowState) -> dict:
    print("[template_builder_agent] building template...")
    return {
        "template_data": {
            "template_id": "template_001",
            "text": "🚀 LangGraph is taking over AI workflows! #AI #LangGraph",
            "media": {"type": "image", "url": "https://example.com/image.png"},
        }
    }


def mock_checker_agent(state: WorkflowState) -> dict:
    revision = state.get("revision_count", 0)
    # Always approve on this dry-run.
    # To test the revision loop, change the condition, e.g.:
    #   status = "needs_revision" if revision == 0 else "approved"
    status = "approved"
    feedback = ""
    print(f"[checker_agent] reviewing... → {status}")
    return {
        "review_status": status,
        "checker_feedback": feedback,
        "revision_count": revision + (1 if status == "needs_revision" else 0),
    }


# ── graph construction using mock nodes ───────────────────────────────────

def build_test_graph():
    builder = StateGraph(WorkflowState)

    builder.add_node("resource_scrapper",    mock_resource_scrapper)
    builder.add_node("analyzer_agent",       mock_analyzer_agent)
    builder.add_node("template_builder_agent", mock_template_builder_agent)
    builder.add_node("executor",             executor_node)   # real node
    builder.add_node("checker_agent",        mock_checker_agent)
    builder.add_node("post",                 post_node)       # real node

    builder.add_edge(START, "resource_scrapper")
    builder.add_edge("resource_scrapper",      "analyzer_agent")
    builder.add_edge("analyzer_agent",         "template_builder_agent")
    builder.add_edge("template_builder_agent", "executor")
    builder.add_edge("executor",               "checker_agent")

    builder.add_conditional_edges(
        "checker_agent",
        checker_router,   # real router from graph.py
        {
            "analyzer_agent": "analyzer_agent",
            "post": "post",
        },
    )
    builder.add_edge("post", END)

    return builder.compile()


# ── run ───────────────────────────────────────────────────────────────────

async def main():
    print("=" * 60)
    print("  Agentic Workflow — dry run (no LLM / no API keys)")
    print("=" * 60)

    graph = build_test_graph()

    initial_state: WorkflowState = {
        "messages": [],
        "scraped_data": {},
        "analysis_result": {},
        "template_data": {},
        "generated_content": {},
        "review_status": "",
        "checker_feedback": "",
        "revision_count": 0,
        "post_result": {},
    }

    print("\nRunning graph...\n")
    final_state = await graph.ainvoke(initial_state)

    print("\n" + "=" * 60)
    print("  Final state")
    print("=" * 60)
    for key, value in final_state.items():
        if key != "messages":
            print(f"  {key}: {value}")

    print("\n✅ Graph ran successfully — all nodes and edges are wired correctly.")


if __name__ == "__main__":
    asyncio.run(main())
