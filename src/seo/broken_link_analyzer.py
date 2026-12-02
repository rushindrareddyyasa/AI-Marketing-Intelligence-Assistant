from urllib.parse import urljoin

import requests

from src.crawler.website_crawler import validate_public_destination

REDIRECT_STATUSES = {301, 302, 303, 307, 308}

def check_link_status(url: str, max_redirects: int = 5) -> dict:
    """
    Check a URL using GET and manually validate redirect destinations.

    Returns the final HTTP status, redirect history and any error.
    """

    redirect_history = []
    current_url = url

    try:
        current_url = validate_public_destination(current_url)

        for _ in range(max_redirects + 1):

            response = requests.get(
                current_url,
                headers={"User-Agent": "MarketingIntelligenceBot/1.0"},
                timeout=10,
                allow_redirects=False,
                stream=True
            )

            try:
                status_code = response.status_code

                if status_code in REDIRECT_STATUSES:
                    location = response.headers.get("Location")

                    if not location:
                        return{
                            "url": url,
                            "final_url": current_url,
                            "status_code": status_code,
                            "redirect_history": redirect_history,
                            "error": "Redirect response has no Location header."
                        }

                    if len(redirect_history) >= max_redirects:
                        return {
                            "url": url,
                            "final_url": current_url,
                            "status_code": status_code,
                            "redirect_history": redirect_history,
                            "error": f"Exceeded maximum redirects ({max_redirects})."
                        }

                    next_url = urljoin(current_url, location)

                    ## Validate every redirect destination before following it.
                    next_url = validate_public_destination(next_url)

                    redirect_history.append({
                        "from": current_url,
                        "to": next_url
                    })

                    current_url = next_url
                    continue

                return{
                    "url": url,
                    "final_url": current_url,
                    "status_code": status_code,
                    "redirect_history": redirect_history,
                    "error": None
                }
            finally:
                response.close()
        
    except (requests.exceptions.RequestException, ValueError, RuntimeError) as e:
        return {
            "url": url,
            "final_url": current_url,
            "status_code": None,
            "redirect_history": redirect_history,
            "error": str(e)
        }
    

    return {
        "url": url,
        "final_url": current_url,
        "status_code": None,
        "redirect_history": redirect_history,
        "error": "Unexpected error occurred."
    }

def analyze_broken_links(pages: list[dict]) -> dict:
    """
    Analyze unique internal links and preserve their source pages.

    HTTP 403 responses are reported separately as inaccessible.
    They are still included in the total 4xx count.
    """

    link_sources = {}

    # Collect unique URLs and all pages that reference each URL.
    for page in pages:

        source_url = page.get("url")

        for link in page.get("links", []):

            if link not in link_sources:
                link_sources[link] = set()

            if source_url:
                link_sources[link].add(source_url)

    broken_link_details = []
    inaccessible_link_details = []
    unverified_link_details = []

    healthy_links = 0
    broken_links = 0
    inaccessible_links = 0
    unverified_links = 0

    status_4xx_count = 0
    status_5xx_count = 0

    for url, source_pages in link_sources.items():

        result = check_link_status(url)

        status_code = result["status_code"]

        detail = {
            "url": url,
            "status_code": status_code,
            "final_url": result["final_url"],
            "source_pages": sorted(source_pages),
            "redirect_history": result["redirect_history"],
            "error": result["error"]
        }

        if status_code is None:
            unverified_links += 1
            unverified_link_details.append(detail)

        elif 200 <= status_code < 300:
            healthy_links += 1

        elif status_code == 403:
            inaccessible_links += 1
            status_4xx_count += 1
            inaccessible_link_details.append(detail)

        elif 400 <= status_code < 500:
            broken_links += 1
            status_4xx_count += 1
            broken_link_details.append(detail)

        elif 500 <= status_code < 600:
            broken_links += 1
            status_5xx_count += 1
            broken_link_details.append(detail)

        else:
            unverified_links += 1
            unverified_link_details.append(detail)

    return {
        "total_unique_links": len(link_sources),
        "healthy_links": healthy_links,
        "broken_links": broken_links,
        "inaccessible_links": inaccessible_links,
        "unverified_links": unverified_links,
        "status_4xx_count": status_4xx_count,
        "status_5xx_count": status_5xx_count,
        "broken_link_details": broken_link_details,
        "inaccessible_link_details": inaccessible_link_details,
        "unverified_link_details": unverified_link_details
    }
