
import pytest

from src.crawler.site_crawler import crawl_website,get_page_priority


def test_crawl_single_page(monkeypatch):

    def mock_fetch(url):
        return {
            "url": url,
            "status_code": 200,
            "html": "<html><title>Home</title></html>"
        }

    monkeypatch.setattr(
        "src.crawler.site_crawler.fetch_page",
        mock_fetch
    )

    result = crawl_website(
        "https://example.com",
        max_pages=1
    )

    assert result["pages_crawled"] == 1
    assert result["pages"][0]["status_code"] == 200


def test_crawl_multiple_pages(monkeypatch):

    pages = {
        "https://example.com/": """
            <a href="/about">About</a>
            <a href="/products">Products</a>
        """,
        "https://example.com/about": "<title>About</title>",
        "https://example.com/products": "<title>Products</title>"
    }

    def mock_fetch(url):
        return {
            "url": url,
            "status_code": 200,
            "html": pages[url]
        }

    monkeypatch.setattr(
        "src.crawler.site_crawler.fetch_page",
        mock_fetch
    )

    result = crawl_website(
        "https://example.com",
        max_pages=10,
        max_depth=1
    )

    assert result["pages_crawled"] == 3


def test_crawl_page_limit(monkeypatch):

    def mock_fetch(url):
        html = """
            <a href="/page1">Page 1</a>
            <a href="/page2">Page 2</a>
        """

        return {
            "url": url,
            "status_code": 200,
            "html": html
        }

    monkeypatch.setattr(
        "src.crawler.site_crawler.fetch_page",
        mock_fetch
    )

    result = crawl_website(
        "https://example.com",
        max_pages=2,
        max_depth=2
    )

    assert result["pages_crawled"] == 2


def test_invalid_page_limit():

    with pytest.raises(ValueError):
        crawl_website(
            "https://example.com",
            max_pages=0
        )


def test_invalid_depth():

    with pytest.raises(ValueError):
        crawl_website(
            "https://example.com",
            max_depth=-1
        )


def test_normal_page_has_higher_priority():
    assert get_page_priority(
        "https://shopify.com/analytics"
    ) == 0


def test_regional_page_has_lower_priority():
    assert get_page_priority(
        "https://shopify.com/ae?country=ae&lang=en"
    ) == 1


def test_tracking_parameter_does_not_lower_priority():
    assert get_page_priority(
        "https://shopify.com/blog?utm_source=homepage"
    ) == 0

def test_links_collected_at_max_depth(monkeypatch):

    def mock_fetch_page(url):
        return {
            "url": url,
            "status_code": 200,
            "html": """
                <html>
                    <a href="/contact">Contact</a>
                </html>
            """
        }

    monkeypatch.setattr(
        "src.crawler.site_crawler.fetch_page",
        mock_fetch_page
    )

    result = crawl_website(
        "https://example.com",
        max_pages=2,
        max_depth=0
    )

    assert "https://example.com/contact" in result["discovered_links"]
    assert result["pages_crawled"] == 1
    assert len(result["pages"][0]["links"]) == 1