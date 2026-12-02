
from src.seo.title_analyzer import analyze_title
from src.seo.meta_description_analyzer import analyze_meta_description
from src.seo.h1_analyzer import analyze_h1
from src.seo.image_alt_analyzer import analyze_image_alt


POINTS_PER_METRIC = 20


def calculate_seo_score(
    pages: list[dict],
    broken_link_results: dict
) -> dict:
    """
    Calculate a deterministic SEO score out of 100.

    Five equally weighted metrics:
    - Page title
    - Meta description
    - Broken internal links
    - H1 headings
    - Image alt-text coverage

    Failed crawls are excluded from page-level calculations.
    Not-applicable metric weights are redistributed proportionally.
    """

    successful_pages = [
        page for page in pages
        if (
            page.get("status_code") is not None
            and 200 <= page["status_code"] < 300
            and page.get("html")
        )
    ]

    failed_pages = len(pages) - len(successful_pages)

    metric_scores = {}
    metric_details = {}
    applicable_metrics = []
    not_applicable_metrics = []

    # 1. Page title score
    if successful_pages:
        valid_titles = sum(
            analyze_title(page["html"])["status"] == "pass"
            for page in successful_pages
        )

        title_score = (
            valid_titles / len(successful_pages)
        ) * POINTS_PER_METRIC

        metric_scores["title"] = round(title_score, 2)
        metric_details["title"] = {
            "valid_pages": valid_titles,
            "total_pages": len(successful_pages),
            "score": round(title_score, 2)
        }
        applicable_metrics.append("title")
    else:
        metric_scores["title"] = None
        not_applicable_metrics.append("title")

    # 2. Meta description score
    if successful_pages:
        valid_descriptions = sum(
            analyze_meta_description(page["html"])["status"] == "pass"
            for page in successful_pages
        )

        meta_score = (
            valid_descriptions / len(successful_pages)
        ) * POINTS_PER_METRIC

        metric_scores["meta_description"] = round(meta_score, 2)
        metric_details["meta_description"] = {
            "valid_pages": valid_descriptions,
            "total_pages": len(successful_pages),
            "score": round(meta_score, 2)
        }
        applicable_metrics.append("meta_description")
    else:
        metric_scores["meta_description"] = None
        not_applicable_metrics.append("meta_description")

    # 3. Broken internal link score
    healthy_links = broken_link_results.get("healthy_links", 0)
    broken_links = broken_link_results.get("broken_links", 0)

    evaluable_links = healthy_links + broken_links

    if evaluable_links > 0:
        link_score = (
            healthy_links / evaluable_links
        ) * POINTS_PER_METRIC

        metric_scores["broken_links"] = round(link_score, 2)
        metric_details["broken_links"] = {
            "healthy_links": healthy_links,
            "broken_links": broken_links,
            "inaccessible_links": broken_link_results.get(
                "inaccessible_links", 0
            ),
            "unverified_links": broken_link_results.get(
                "unverified_links", 0
            ),
            "evaluable_links": evaluable_links,
            "score": round(link_score, 2)
        }
        applicable_metrics.append("broken_links")
    else:
        metric_scores["broken_links"] = None
        not_applicable_metrics.append("broken_links")

    # 4. H1 heading score
    if successful_pages:
        h1_points = 0

        for page in successful_pages:
            h1_result = analyze_h1(page["html"])

            if h1_result["status"] == "pass":
                h1_points += POINTS_PER_METRIC

            elif h1_result["status"] == "warning":
                h1_points += POINTS_PER_METRIC / 2

        h1_score = h1_points / len(successful_pages)

        metric_scores["h1"] = round(h1_score, 2)
        metric_details["h1"] = {
            "total_pages": len(successful_pages),
            "score": round(h1_score, 2)
        }
        applicable_metrics.append("h1")
    else:
        metric_scores["h1"] = None
        not_applicable_metrics.append("h1")

    # 5. Image alt-text coverage score
    image_results = [
        analyze_image_alt(page["html"])
        for page in successful_pages
    ]

    pages_with_images = [
        result for result in image_results
        if result["total_images"] > 0
    ]

    if pages_with_images:
        average_coverage = sum(
            result["alt_coverage_percentage"]
            for result in pages_with_images
        ) / len(pages_with_images)

        image_score = (
            average_coverage / 100
        ) * POINTS_PER_METRIC

        metric_scores["image_alt"] = round(image_score, 2)
        metric_details["image_alt"] = {
            "pages_with_images": len(pages_with_images),
            "average_coverage_percentage": round(
                average_coverage, 2
            ),
            "score": round(image_score, 2)
        }
        applicable_metrics.append("image_alt")
    else:
        metric_scores["image_alt"] = None
        not_applicable_metrics.append("image_alt")

    # Redistribute points for metrics that are not applicable.
    if applicable_metrics:
        total_earned_points = sum(
            metric_scores[metric]
            for metric in applicable_metrics
        )

        overall_score = (
            total_earned_points /
            (len(applicable_metrics) * POINTS_PER_METRIC)
        ) * 100

        overall_score = round(overall_score, 2)
        score_status = "available"
    else:
        overall_score = None
        score_status = "not_available"

    return {
        "overall_score": overall_score,
        "maximum_score": 100,
        "score_status": score_status,
        "metric_scores": metric_scores,
        "metric_details": metric_details,
        "applicable_metrics": applicable_metrics,
        "not_applicable_metrics": not_applicable_metrics,
        "successful_pages": len(successful_pages),
        "failed_pages": failed_pages
    }
