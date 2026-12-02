
import pytest

from src.core import audit_pipeline


@pytest.fixture
def mock_crawl_result():
    return {
        "website": "https://example.com",
        "pages_crawled": 2,
        "max_pages": 30,
        "max_depth": 2,
        "pages": [
            {
                "url": "https://example.com/",
                "depth": 0,
                "status_code": 200,
                "html": "<html><title>Example website</title></html>",
                "links": ["https://example.com/about"],
                "error": None,
            },
            {
                "url": "https://example.com/about",
                "depth": 1,
                "status_code": 404,
                "html": None,
                "links": [],
                "error": "HTTP error",
            },
        ],
        "discovered_links": ["https://example.com/about"],
    }


@pytest.fixture
def mock_seo_score():
    return {
        "overall_score": 80,
        "maximum_score": 100,
        "score_status": "available",
        "metric_scores": {
            "title": 20,
            "meta_description": 20,
            "broken_links": 10,
            "h1": 20,
            "image_alt": 10,
        },
        "metric_details": {},
        "applicable_metrics": 5,
        "not_applicable_metrics": [],
        "successful_pages": 1,
        "failed_pages": 1,
    }


def test_successful_audit_returns_structured_result(
    monkeypatch, mock_crawl_result, mock_seo_score
):
    monkeypatch.setattr(
        audit_pipeline,
        "crawl_website",
        lambda **kwargs: mock_crawl_result,
    )

    monkeypatch.setattr(
        audit_pipeline,
        "analyze_title",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_meta_description",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_h1",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_image_alt",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_canonical",
        lambda html, page_url: {"status": "pass"},
    )

    monkeypatch.setattr(
        audit_pipeline,
        "analyze_broken_links",
        lambda pages: {"total_links_checked": 1},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "calculate_seo_score",
        lambda pages, broken_link_results: mock_seo_score,
    )
    monkeypatch.setattr(
        audit_pipeline,
        "generate_recommendations",
        lambda audit_data: {
            "status": "success",
            "recommendations": [],
            "error": None,
        },
    )

    result = audit_pipeline.run_audit("https://example.com")

    assert result["website"] == "https://example.com"
    assert "crawl" in result
    assert "seo" in result
    assert "ai" in result

    assert result["seo"]["overall_score"]["overall_score"] == 80
    assert len(result["seo"]["page_results"]) == 1

    # Raw HTML must not be included in the API-facing result.
    assert "html" not in result["crawl"]["pages"][0]

    # Crawl metadata should remain available.
    assert result["crawl"]["pages"][0]["url"] == "https://example.com/"
    assert result["crawl"]["pages"][0]["status_code"] == 200
    assert "discovered_links_count" in result["crawl"]


def test_failed_pages_are_excluded_from_page_analysis(
    monkeypatch, mock_crawl_result, mock_seo_score
):
    monkeypatch.setattr(
        audit_pipeline,
        "crawl_website",
        lambda **kwargs: mock_crawl_result,
    )

    analyzed_pages = []

    def mock_title_analyzer(html):
        analyzed_pages.append(html)
        return {"status": "pass"}

    monkeypatch.setattr(
        audit_pipeline, "analyze_title", mock_title_analyzer
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_meta_description",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_h1",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_image_alt",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_canonical",
        lambda html, page_url: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_broken_links",
        lambda pages: {},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "calculate_seo_score",
        lambda pages, broken_link_results: mock_seo_score,
    )
    monkeypatch.setattr(
        audit_pipeline,
        "generate_recommendations",
        lambda audit_data: {"status": "unavailable", "recommendations": []},
    )

    result = audit_pipeline.run_audit("https://example.com")

    assert len(analyzed_pages) == 1
    assert len(result["seo"]["page_results"]) == 1
    assert result["crawl"]["pages_crawled"] == 2


def test_gemini_unavailable_does_not_invalidate_audit(
    monkeypatch, mock_crawl_result, mock_seo_score
):
    monkeypatch.setattr(
        audit_pipeline,
        "crawl_website",
        lambda **kwargs: mock_crawl_result,
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_title",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_meta_description",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_h1",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_image_alt",
        lambda html: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_canonical",
        lambda html, page_url: {"status": "pass"},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_broken_links",
        lambda pages: {},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "calculate_seo_score",
        lambda pages, broken_link_results: mock_seo_score,
    )
    monkeypatch.setattr(
        audit_pipeline,
        "generate_recommendations",
        lambda audit_data: {
            "status": "unavailable",
            "recommendations": [],
            "error": "Gemini API unavailable",
        },
    )

    result = audit_pipeline.run_audit("https://example.com")

    assert result["seo"]["overall_score"]["overall_score"] == 80
    assert result["ai"]["status"] == "unavailable"


def test_invalid_crawl_input_error_is_propagated(monkeypatch):
    def mock_crawler(**kwargs):
        raise ValueError("Invalid website URL")

    monkeypatch.setattr(
        audit_pipeline, "crawl_website", mock_crawler
    )

    with pytest.raises(ValueError, match="Invalid website URL"):
        audit_pipeline.run_audit("invalid-url")


def test_no_successful_pages_returns_audit_result(
    monkeypatch, mock_seo_score
):
    crawl_result = {
        "website": "https://example.com",
        "pages_crawled": 1,
        "max_pages": 30,
        "max_depth": 2,
        "pages": [
            {
                "url": "https://example.com/",
                "depth": 0,
                "status_code": 500,
                "html": None,
                "links": [],
                "error": "Server error",
            }
        ],
        "discovered_links": [],
    }

    monkeypatch.setattr(
        audit_pipeline,
        "crawl_website",
        lambda **kwargs: crawl_result,
    )
    monkeypatch.setattr(
        audit_pipeline,
        "analyze_broken_links",
        lambda pages: {},
    )
    monkeypatch.setattr(
        audit_pipeline,
        "calculate_seo_score",
        lambda pages, broken_link_results: {
            **mock_seo_score,
            "overall_score": None,
            "score_status": "unavailable",
            "successful_pages": 0,
            "failed_pages": 1,
        },
    )
    monkeypatch.setattr(
        audit_pipeline,
        "generate_recommendations",
        lambda audit_data: {
            "status": "unavailable",
            "recommendations": [],
        },
    )

    result = audit_pipeline.run_audit("https://example.com")

    assert result["seo"]["page_results"] == []
    assert result["seo"]["overall_score"]["overall_score"] is None
    assert result["crawl"]["pages_crawled"] == 1
