
import pytest
import requests

from src.crawler.website_crawler import (
    validate_website_url,
    fetch_page,
    parse_html,
    extract_internal_links,
)


def test_valid_url():
    result = validate_website_url("shopify.com")
    assert result == "https://shopify.com"


def test_invlaid_protocol():
    with pytest.raises(ValueError):
        validate_website_url("ftp://example.com")


def test_empty_url():
    with pytest.raises(ValueError):
        validate_website_url("")


def test_parse_html():
    html = "<html><head><title>Test Page</title></head></html>"
    soup = parse_html(html)

    assert soup.title.text == "Test Page"


def test_empty_html():
    with pytest.raises(ValueError):
        parse_html("")


def test_fetch_success(monkeypatch):
    class MockResponse:
        url = "https://example.com/"
        status_code = 200
        text = "<html><title>Example</title></html>"
        headers = {"Content-Type": "text/html"}

        def raise_for_status(self):
            pass

        def close(self):
            pass

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(
        requests.Session,
        "get",
        mock_get
    )

    result = fetch_page("https://example.com")

    assert result["status_code"] == 200
    assert "Example" in result["html"]


def test_fetch_http_error(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.exceptions.HTTPError("404 Client Error")

    monkeypatch.setattr(
        requests.Session,
        "get",
        mock_get
    )

    with pytest.raises(RuntimeError):
        fetch_page("https://example.com")


def test_extract_internal_links():
    html = """
    <html>
        <body>
            <a href="/pricing">Pricing</a>
            <a href="https://www.shopify.com/blog">Blog</a>
            <a href="https://www.youtube.com/shopify">YouTube</a>
            <a href="mailto:hello@example.com">Email</a>
            <a href="#features">Features</a>
        </body>
    </html>
    """

    links = extract_internal_links(
        html,
        "https://www.shopify.com/"
    )

    assert "https://www.shopify.com/pricing" in links
    assert "https://www.shopify.com/blog" in links

    assert not any("youtube.com" in link for link in links)
    assert not any("mailto:" in link for link in links)


def test_duplicate_links_removed():
    html = """
    <a href="/pricing">Pricing</a>
    <a href="/pricing">Pricing Again</a>
    """

    links = extract_internal_links(
        html,
        "https://www.shopify.com/"
    )

    assert links.count("https://www.shopify.com/pricing") == 1


def test_empty_html_link_extraction():
    with pytest.raises(ValueError):
        extract_internal_links(
            "",
            "https://www.shopify.com/"
        )


def test_crawler_session_does_not_use_environment_proxies(monkeypatch):
    original_session = requests.Session

    class MockSession(original_session):
        def __init__(self):
            super().__init__()
            self.trust_env = True

        def get(self, *args, **kwargs):
            assert self.trust_env is False

            class MockResponse:
                url = "https://example.com/"
                status_code = 200
                text = "<html><title>Example</title></html>"
                headers = {"Content-Type": "text/html"}

                def raise_for_status(self):
                    pass

                def close(self):
                    pass

            return MockResponse()

    monkeypatch.setattr(
        requests,
        "Session",
        MockSession
    )

    result = fetch_page("https://example.com")

    assert result["status_code"] == 200
