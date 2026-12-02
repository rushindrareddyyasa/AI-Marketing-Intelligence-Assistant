
from collections import deque
from urllib.parse import parse_qs, urlsplit

from src.crawler.website_crawler import (
    fetch_page,
    extract_internal_links,
    normalize_crawl_url,
)


def get_page_priority(url: str) -> int:
    """
    Assign crawling priority to internal URLs.

    0 = Normal internal page
    1 = Localized page with country/language parameters
    """

    query_params = parse_qs(urlsplit(url).query)

    if "country" in query_params or "lang" in query_params:
        return 1

    return 0


def crawl_website(
    start_url: str,
    max_pages: int = 30,
    max_depth: int = 2
) -> dict:
    """
    Crawl internal website pages using breadth-first search.

    Links are collected from every successfully fetched page.
    Only pages within max_depth are scheduled for crawling.
    """

    if max_pages < 1:
        raise ValueError("Maximum pages must be at least 1.")

    if max_depth < 0:
        raise ValueError("Maximum depth cannot be negative.")

    start_url = normalize_crawl_url(start_url)

    base_host = urlsplit(start_url).hostname

    queue = deque([(start_url, 0)])
    visited = set()

    pages = []
    discovered_links = set()

    while queue and len(visited) < max_pages:

        current_url, depth = queue.popleft()

        normalized_url = normalize_crawl_url(current_url)

        if normalized_url in visited:
            continue

        visited.add(normalized_url)

        page_result = {
            "url": current_url,
            "depth": depth,
            "status_code": None,
            "html": None,
            "links": [],
            "error": None
        }

        try:
            result = fetch_page(current_url)

            page_result["url"] = result["url"]
            page_result["status_code"] = result["status_code"]
            page_result["html"] = result["html"]

            # Step 1: Always extract and record internal links.
            links = extract_internal_links(
                result["html"],
                result["url"]
            )

            page_result["links"] = links
            discovered_links.update(links)

            # Step 2: Schedule new pages only within maximum depth.
            if depth < max_depth:

                prioritized_links = sorted(
                    links,
                    key=lambda link: (get_page_priority(link), link)
                )

                for link in prioritized_links:

                    link_url = normalize_crawl_url(link)

                    link_host = urlsplit(link_url).hostname

                    if link_host != base_host:
                        continue

                    if link_url not in visited:
                        queue.append((link_url, depth + 1))

        except (RuntimeError, ValueError) as error:
            page_result["error"] = str(error)

        pages.append(page_result)

    return {
        "website": start_url,
        "pages_crawled": len(pages),
        "max_pages": max_pages,
        "max_depth": max_depth,
        "pages": pages,
        "discovered_links": sorted(discovered_links)
    }
