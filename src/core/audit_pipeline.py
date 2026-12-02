
from src.crawler.site_crawler import crawl_website

from src.seo.title_analyzer import analyze_title
from src.seo.meta_description_analyzer import analyze_meta_description
from src.seo.broken_link_analyzer import analyze_broken_links
from src.seo.h1_analyzer import analyze_h1
from src.seo.image_alt_analyzer import analyze_image_alt
from src.seo.canonical_analyzer import analyze_canonical
from src.seo.seo_scorer import calculate_seo_score

from src.ai.recommendation_generator import generate_recommendations

def run_audit(
    website_url: str,
    max_pages: int = 30,
    max_depth: int = 2,
) -> dict:
    """
    Run a complete website SEO audit.

    Crawling and SEO scoring are deterministic.
    Gemini is used only to generate recommendations.
    """
    # 1. Crawl the Website
    crawl_result = crawl_website(
        start_url = website_url,
        max_pages = max_pages,
        max_depth = max_depth
    )

    pages = crawl_result["pages"]

    #2. Select successfully fetched HTML pages
    successful_pages = [
        page for page in pages
        if (
            page.get("status_code") is not None
            and 200 <= page["status_code"] < 300
            and page.get("html")
        )
    ]

    # 3. Run SEO analyserson each sucessful page
    page_results = []

    for page in successful_pages:
        html = page["html"]
        page_url = page["url"]


        page_results.append({
            "url": page_url,
            "status_code": page["status_code"],
            "title": analyze_title(html),
            "meta_description": analyze_meta_description(html),
            "h1": analyze_h1(html),
            "image_alt": analyze_image_alt(html),
            "canonical": analyze_canonical(html, page_url)
        })
    
    #4. Analyze internal links.
    broken_link_results = analyze_broken_links(pages)

    #5. Calculate overall SEO score
    seo_score = calculate_seo_score(
        pages = pages,
        broken_link_results = broken_link_results
    )

    #6. Prepare verified findings for gemini
    # The LLM reveives the actual analyzer results,not the invented metrics.

    audit_data = {
        "website": crawl_result["website"],
        "overall_score": seo_score["overall_score"],
        "metric_scores": seo_score["metric_scores"],
        "page_findings": page_results,
        "broken_link_findings": broken_link_results,
        "crawl_summary": {
            "pages_crawled": crawl_result["pages_crawled"],
            "successful_pages": seo_score["successful_pages"],
            "failed_pages": seo_score["failed_pages"]
        }
    }

    #7. Generate recommendations using Gemini
    recommendations = generate_recommendations(audit_data)

    
    # 8. Prepare a compact crawl summary without raw HTML.
    crawl_summary = {
        "website": crawl_result["website"],
        "pages_crawled": crawl_result["pages_crawled"],
        "max_pages": crawl_result["max_pages"],
        "max_depth": crawl_result["max_depth"],
        "pages": [
            {
                "url": page["url"],
                "depth": page["depth"],
                "status_code": page["status_code"],
                "links_count": len(page.get("links", [])),
                "error": page.get("error"),
            }
            for page in pages
        ],
        "discovered_links_count": len(
            crawl_result["discovered_links"]
        ),
    }

    # 9. Return the complete audit without raw HTML.
    return {
        "website": crawl_result["website"],
        "crawl": crawl_summary,
        "seo": {
            "overall_score": seo_score,
            "page_results": page_results,
            "broken_links": broken_link_results
        },
        "ai": recommendations
    }
