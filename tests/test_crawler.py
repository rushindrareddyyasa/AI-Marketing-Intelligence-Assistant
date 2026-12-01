import pytest
import requests

from src.crawler.website_crawler import(
    validate_website_url,
    fetch_page,
    parse_html,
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

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(requests, "get", mock_get)

    result = fetch_page("https://example.com")

    assert result["status_code"] == 200
    assert "Example" in result["html"]

def test_fetch_http_error(monkeypatch):
    def mock_get(*args, **kwargs):
        response = requests.Response()
        response.status_code = 404
        raise requests.exceptions.HTTPError(
            "404 Client Error"
        )

    monkeypatch.setattr(requests, "get", mock_get)

    with pytest.raises(RuntimeError):
        fetch_page("https://example.com")