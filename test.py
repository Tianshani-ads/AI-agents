# """
# test.py — dry-run the agentic workflow without a real LLM.

# Builds the LangGraph graph directly using mock node functions so the
# full flow can be exercised without API keys.

# Run from Tianshani-back/:
#     python test.py
# """
# import asyncio

# from langgraph.graph import END, START, StateGraph

# # Import the real helper nodes & router from graph.py
# from app.workflows.graph import checker_router, executor_node, post_node
# from app.workflows.state import WorkflowState


# # ── mock node functions (replace real LLM-backed nodes) ───────────────────

# def mock_resource_scrapper(state: WorkflowState) -> dict:
#     print("[resource_scrapper] scraping sources...")
#     return {
#         "scraped_data": {
#             "fb": {"posts": ["post1", "post2"]},
#             "instagram": {"posts": ["img1"]},
#             "website": {"content": "Home page text"},
#             "trends": {"trending": ["AI", "LangGraph"]},
#         }
#     }


# def mock_analyzer_agent(state: WorkflowState) -> dict:
#     revision = state.get("revision_count", 0)
#     feedback = state.get("checker_feedback", "")
#     print(f"[analyzer_agent] analysing... (revision={revision}, feedback={repr(feedback)})")
#     return {
#         "analysis_result": {
#             "summary": "Trending topic: AI & LangGraph",
#             "tone": "informative",
#             "revision": revision,
#         }
#     }


# def mock_template_builder_agent(state: WorkflowState) -> dict:
#     print("[template_builder_agent] building template...")
#     return {
#         "template_data": {
#             "template_id": "template_001",
#             "text": "🚀 LangGraph is taking over AI workflows! #AI #LangGraph",
#             "media": {"type": "image", "url": "https://example.com/image.png"},
#         }
#     }


# def mock_checker_agent(state: WorkflowState) -> dict:
#     revision = state.get("revision_count", 0)
#     # Always approve on this dry-run.
#     # To test the revision loop, change the condition, e.g.:
#     #   status = "needs_revision" if revision == 0 else "approved"
#     status = "approved"
#     feedback = ""
#     print(f"[checker_agent] reviewing... → {status}")
#     return {
#         "review_status": status,
#         "checker_feedback": feedback,
#         "revision_count": revision + (1 if status == "needs_revision" else 0),
#     }


# # ── graph construction using mock nodes ───────────────────────────────────

# def build_test_graph():
#     builder = StateGraph(WorkflowState)

#     builder.add_node("resource_scrapper",    mock_resource_scrapper)
#     builder.add_node("analyzer_agent",       mock_analyzer_agent)
#     builder.add_node("template_builder_agent", mock_template_builder_agent)
#     builder.add_node("executor",             executor_node)   # real node
#     builder.add_node("checker_agent",        mock_checker_agent)
#     builder.add_node("post",                 post_node)       # real node

#     builder.add_edge(START, "resource_scrapper")
#     builder.add_edge("resource_scrapper",      "analyzer_agent")
#     builder.add_edge("analyzer_agent",         "template_builder_agent")
#     builder.add_edge("template_builder_agent", "executor")
#     builder.add_edge("executor",               "checker_agent")

#     builder.add_conditional_edges(
#         "checker_agent",
#         checker_router,   # real router from graph.py
#         {
#             "analyzer_agent": "analyzer_agent",
#             "post": "post",
#         },
#     )
#     builder.add_edge("post", END)

#     return builder.compile()


# # ── run ───────────────────────────────────────────────────────────────────

# async def main():
#     print("=" * 60)
#     print("  Agentic Workflow — dry run (no LLM / no API keys)")
#     print("=" * 60)

#     graph = build_test_graph()

#     initial_state: WorkflowState = {
#         "messages": [],
#         "scraped_data": {},
#         "analysis_result": {},
#         "template_data": {},
#         "generated_content": {},
#         "review_status": "",
#         "checker_feedback": "",
#         "revision_count": 0,
#         "post_result": {},
#     }

#     print("\nRunning graph...\n")
#     final_state = await graph.ainvoke(initial_state)

#     print("\n" + "=" * 60)
#     print("  Final state")
#     print("=" * 60)
#     for key, value in final_state.items():
#         if key != "messages":
#             print(f"  {key}: {value}")

#     print("\n✅ Graph ran successfully — all nodes and edges are wired correctly.")


# if __name__ == "__main__":
#     asyncio.run(main())





import asyncio
import json
from app.workflows.agents.scraper import resource_scrapper_node
from langchain_core.messages import HumanMessage

async def main() -> None:
    print("==========================================")
    print("   Agentic Workflow - Scraper Node Test")
    print("==========================================\n")
    
    # 1. Ask user for input (this mimics asking the agent/graph to run)
    target_url = input("Enter the Facebook URL to scrape: ").strip()
    if not target_url:
        print("No URL provided. Exiting.")
        return

    print(f"\n[Graph Start] Initializing state with URL: {target_url} ...")
    
    # 2. Simulate the initial graph state 
    # The LangGraph StateGraph will populate the 'messages' array with the HumanMessage.
    initial_state = {
        "messages": [HumanMessage(content=target_url)],
        "product_image": "https://example.com/product.jpg",
        "post_description": "I want a post about a new luxury watch with a focus on elegance.",
        "scraped_data": {},
        "analysis_result": {},
        "template_data": {},
        "generated_content": {},
        "review_status": "",
        "checker_feedback": "",
        "revision_count": 0,
        "post_result": {},
    }
    
    # 3. Run the resource_scrapper_node (the first step in the graph)
    print("\n[Node: resource_scrapper_node] Executing...")
    result_state = await resource_scrapper_node(initial_state)
    
    # Print the output that would be pushed to the graph state!
    print("\n=== OUTPUT STATE PASSED TO NEXT NODE ===")
    print(json.dumps(result_state, indent=2))

if __name__ == '__main__':
    asyncio.run(main())
# import asyncio
# from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext

# async def main() -> None:
#     # Initialize the crawler
#     # Headless MUST be True when running inside a Docker container without a GUI
#     crawler = PlaywrightCrawler(
#         max_requests_per_crawl=10,
#         headless=True, 
#         browser_type='chromium'
#     )

#     # Define the default request handler
#     @crawler.router.default_handler
#     async def request_handler(context: PlaywrightCrawlingContext) -> None:
#         context.log.info(f"Navigating to {context.request.url} ...")
#         page = context.page

#         try:
#             # Facebook is slow. We wait for the 'h1' tag to ensure the framework has loaded.
#             await page.wait_for_selector('h1', timeout=15000)
            
#             # Extract the Page Name
#             page_name = await page.locator('h1').inner_text()
#             context.log.info(f"Successfully loaded page: {page_name}")

#             # 1. Extract Text Posts
#             # Facebook consistently uses 'dir="auto"' for user-generated text blocks.
#             elements = await page.locator('div[dir="auto"]').all_inner_texts()
#             post_content = [text.strip() for text in elements if len(text.strip()) > 30]

#             # 2. Extract Image URLs
#             # Grab all image tags on the page
#             image_locators = await page.locator('img').all()
#             image_urls = []
            
#             for img in image_locators:
#                 src = await img.get_attribute('src')
#                 # Facebook's high-res images are usually hosted on domains containing 'scontent'
#                 # We filter for this to ignore tiny UI icons, emojis, and tracking pixels
#                 if src and 'scontent' in src:
#                     image_urls.append(src)

#             # Deduplicate the list in case of overlapping selectors
#             image_urls = list(set(image_urls))
#             context.log.info(f"Found {len(image_urls)} media images.")

#             # 3. Push everything to the JSON dataset
#             await context.push_data({
#                 'url': context.request.url,
#                 'page_name': page_name,
#                 'scraped_posts': post_content[:5],
#                 'image_urls': image_urls[:10] # Limiting to top 10 for testing
#             })

#         except Exception as e:
#             context.log.error(f"Failed to extract data: {e}")

#     # Start the crawl on a target public page
#     await crawler.run(['https://www.facebook.com/zuck'])

# if __name__ == '__main__':
#     # Run the async event loop
#     asyncio.run(main())