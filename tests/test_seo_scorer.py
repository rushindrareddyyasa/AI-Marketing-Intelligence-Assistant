
from src.seo import seo_scorer


def make_page(html="<html></html>", status_code=200):
    return {
        "url": "https://example.com/",
        "status_code": status_code,
        "html": html
    }


def mock_page_analyzers(monkeypatch, title="pass", meta="pass",
                        h1="pass", image_coverage=100.0,
                        total_images=1):

    monkeypatch.setattr(
        seo_scorer,
        "analyze_title",
        lambda html: {"status": title}
    )

    monkeypatch.setattr(
        seo_scorer,
        "analyze_meta_description",
        lambda html: {"status": meta}
    )

    monkeypatch.setattr(
        seo_scorer,
        "analyze_h1",
        lambda html: {"status": h1}
    )

    monkeypatch.setattr(
        seo_scorer,
        "analyze_image_alt",
        lambda html: {
            "total_images": total_images,
            "alt_coverage_percentage": image_coverage
        }
    )


def test_all_metrics_score_100(monkeypatch):
    mock_page_analyzers(monkeypatch)

    pages = [make_page()]

    links = {
        "healthy_links": 10,
        "broken_links": 0,
        "inaccessible_links": 0,
        "unverified_links": 0
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["overall_score"] == 100.0
    assert result["score_status"] == "available"
    assert len(result["applicable_metrics"]) == 5


def test_all_metrics_score_zero(monkeypatch):
    mock_page_analyzers(
        monkeypatch,
        title="fail",
        meta="fail",
        h1="fail",
        image_coverage=0.0
    )

    pages = [make_page()]

    links = {
        "healthy_links": 0,
        "broken_links": 10
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["overall_score"] == 0.0


def test_h1_warning_gets_half_points(monkeypatch):
    mock_page_analyzers(monkeypatch, h1="warning")

    pages = [make_page()]

    links = {
        "healthy_links": 10,
        "broken_links": 0
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["metric_scores"]["h1"] == 10.0


def test_broken_link_score(monkeypatch):
    mock_page_analyzers(monkeypatch)

    pages = [make_page()]

    links = {
        "healthy_links": 8,
        "broken_links": 2
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["metric_scores"]["broken_links"] == 16.0


def test_not_applicable_image_metric_is_redistributed(monkeypatch):
    mock_page_analyzers(
        monkeypatch,
        total_images=0
    )

    pages = [make_page()]

    links = {
        "healthy_links": 10,
        "broken_links": 0
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["metric_scores"]["image_alt"] is None
    assert "image_alt" in result["not_applicable_metrics"]
    assert result["overall_score"] == 100.0


def test_failed_crawled_pages_are_excluded(monkeypatch):
    mock_page_analyzers(monkeypatch)

    pages = [
        make_page(status_code=200),
        make_page(html=None, status_code=None)
    ]

    links = {
        "healthy_links": 10,
        "broken_links": 0
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["successful_pages"] == 1
    assert result["failed_pages"] == 1


def test_no_evaluable_links_are_not_applicable(monkeypatch):
    mock_page_analyzers(monkeypatch)

    pages = [make_page()]

    links = {
        "healthy_links": 0,
        "broken_links": 0,
        "inaccessible_links": 2,
        "unverified_links": 3
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["metric_scores"]["broken_links"] is None
    assert "broken_links" in result["not_applicable_metrics"]


def test_no_successful_pages():
    pages = [
        make_page(html=None, status_code=None)
    ]

    links = {
        "healthy_links": 0,
        "broken_links": 0
    }

    result = seo_scorer.calculate_seo_score(pages, links)

    assert result["overall_score"] is None
    assert result["score_status"] == "not_available"
    assert result["successful_pages"] == 0
    assert result["failed_pages"] == 1
