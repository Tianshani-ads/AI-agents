"""
Scraping-related tool stubs.

These are registered with the resource-scrapper node and the analyzer agent.
Implement the actual logic inside each function body when ready.
"""
import asyncio
from typing import List, Dict, Any
from langchain_core.tools import tool
from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext


# ── resource-scrapper tools ────────────────────────────────────────────────

@tool
async def fb_page_scrapper(page_url: str) -> List[Dict[str, Any]]:
    """Scrape a Facebook page and return its posts/metadata."""
    print(f"[*] Starting Facebook scraper for: {page_url}")
    extracted_data = []

    crawler = PlaywrightCrawler(
        max_requests_per_crawl=10,
        headless=True,
        browser_type='chromium'
    )

    @crawler.router.default_handler
    async def request_handler(context: PlaywrightCrawlingContext) -> None:
        context.log.info(f"Navigating to {context.request.url} ...")
        page = context.page

        try:
            # Try multiple selectors for the page title/header
            header_selectors = ['h1', 'span[role="heading"]', 'title']
            page_name = "Unknown Page"
            
            for selector in header_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=5000)
                    element = page.locator(selector).first
                    text = await element.inner_text()
                    if text.strip():
                        page_name = text.strip()
                        break
                except Exception:
                    continue
                    
            context.log.info(f"Successfully identified page: {page_name}")
            print(f"[+] Page identified: {page_name}")

            # --- Scroll down to load more posts ---
            # To get 10 posts, we probably need a few scrolls.
            print("[*] Scrolling to load more posts...")
            for _ in range(15):
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2) # Wait for content to load

            # Target the individual post containers
            # Facebook wraps individual feed posts in divs with role="article"
            await page.wait_for_selector('div[role="article"]', timeout=15000)
            articles = await page.locator('div[role="article"]').all()
            
            print(f"[*] Found {len(articles)} potential posts after scrolling.")
            posts = []
            
            # Loop through each post container to group its specific text and images
            # Target at least 10 posts (up to 15)
            for i, article in enumerate(articles[:15]):
                # Get the text for THIS specific post
                text_elements = await article.locator('div[dir="auto"]').all_inner_texts()
                post_text = "\n".join([t.strip() for t in text_elements if t.strip()])
                
                # Get the images for THIS specific post
                image_locators = await article.locator('img').all()
                post_images = []
                for img in image_locators:
                    src = await img.get_attribute('src')
                    if src and ('scontent' in src or 'external.f' in src):
                        post_images.append(src)
                
                post_images = list(set(post_images)) # Deduplicate images

                if post_text or post_images:
                    print(f"    [post {i+1}] {len(post_text)} chars, {len(post_images)} images")
                    posts.append({
                        "id": i + 1,
                        "text": post_text[:500] + ("..." if len(post_text) > 500 else ""),
                        "images": post_images[:3]
                    })

            extracted_data.append({
                'url': context.request.url,
                'page_name': page_name,
                'posts_count': len(posts),
                'posts': posts
            })

        except Exception as e:
            context.log.error(f"Failed to extract data: {e}")
            print(f"[-] Scrape error: {e}")

    # Run the crawler
    try:
        await crawler.run([page_url])
    except Exception as e:
        print(f"[-] Crawler execution failed: {e}")
    
    print(f"[*] Finished Facebook scraper. Extracted {len(extracted_data)} page results.")
    return extracted_data


@tool
def insta_scrapper(profile_url: str) -> dict:
    """Scrape an Instagram profile and return posts/metadata."""
    raise NotImplementedError("insta_scrapper is not yet implemented")


@tool
def website_scrapper(website_url: str) -> dict:
    """Scrape a generic website and return its content."""
    raise NotImplementedError("website_scrapper is not yet implemented")


@tool
def recent_trend_tool(topic: str) -> dict:
    """Fetch the most recent trends related to a given topic."""
    raise NotImplementedError("recent_trend_tool is not yet implemented")
