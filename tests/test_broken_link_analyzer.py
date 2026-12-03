
import requests

from src.seo import broken_link_analyzer as analyzer


class MockResponse:
    def __init__(self, status_code, headers=None):
        self.status_code = status_code
        self.headers = headers or {}
        self.closed = False

    def close(self):
        self.closed = True


def test_healthy_link(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    monkeypatch.setattr(
        requests.Session,
        "get",
        lambda *args, **kwargs: MockResponse(200)
    )

    result = analyzer.check_link_status("https://example.com/about")

    assert result["status_code"] == 200
    assert result["error"] is None


def test_broken_404_link(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    monkeypatch.setattr(
        requests.Session,
        "get",
        lambda *args, **kwargs: MockResponse(404)
    )

    result = analyzer.check_link_status("https://example.com/missing")

    assert result["status_code"] == 404


def test_server_error_500(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    monkeypatch.setattr(
        requests.Session,
        "get",
        lambda *args, **kwargs: MockResponse(500)
    )

    result = analyzer.check_link_status("https://example.com/error")

    assert result["status_code"] == 500


def test_403_is_reported_separately(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "check_link_status",
        lambda url: {
            "url": url,
            "final_url": url,
            "status_code": 403,
            "redirect_history": [],
            "error": None
        }
    )

    pages = [{
        "url": "https://example.com/",
        "links": ["https://example.com/private"]
    }]

    result = analyzer.analyze_broken_links(pages)

    assert result["inaccessible_links"] == 1
    assert result["broken_links"] == 0
    assert result["status_4xx_count"] == 1


def test_redirect_ends_with_200(monkeypatch):
    responses = [
        MockResponse(301, {"Location": "/new-page"}),
        MockResponse(200)
    ]

    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    monkeypatch.setattr(
        requests.Session,
        "get",
        lambda *args, **kwargs: responses.pop(0)
    )

    result = analyzer.check_link_status("https://example.com/old-page")

    assert result["status_code"] == 200
    assert len(result["redirect_history"]) == 1


def test_duplicate_destination_checked_once(monkeypatch):
    call_count = 0

    def mock_check(url):
        nonlocal call_count
        call_count += 1

        return {
            "url": url,
            "final_url": url,
            "status_code": 200,
            "redirect_history": [],
            "error": None
        }

    monkeypatch.setattr(
        analyzer,
        "check_link_status",
        mock_check
    )

    pages = [
        {
            "url": "https://example.com/",
            "links": ["https://example.com/about"]
        },
        {
            "url": "https://example.com/blog",
            "links": ["https://example.com/about"]
        }
    ]

    result = analyzer.analyze_broken_links(pages)

    assert call_count == 1
    assert result["total_unique_links"] == 1


def test_broken_link_preserves_all_source_pages(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "check_link_status",
        lambda url: {
            "url": url,
            "final_url": url,
            "status_code": 404,
            "redirect_history": [],
            "error": None
        }
    )

    pages = [
        {
            "url": "https://example.com/",
            "links": ["https://example.com/missing"]
        },
        {
            "url": "https://example.com/blog",
            "links": ["https://example.com/missing"]
        }
    ]

    result = analyzer.analyze_broken_links(pages)

    details = result["broken_link_details"][0]

    assert len(details["source_pages"]) == 2
    assert result["broken_links"] == 1


def test_timeout_is_unverified(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    def mock_get(*args, **kwargs):
        raise requests.exceptions.Timeout("Request timed out")

    monkeypatch.setattr(
        requests.Session,
        "get",
        mock_get
    )

    result = analyzer.check_link_status("https://example.com/slow")

    assert result["status_code"] is None
    assert result["error"] is not None


def test_connection_error_is_unverified(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    def mock_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Connection failed")

    monkeypatch.setattr(
        requests.Session,
        "get",
        mock_get
    )

    result = analyzer.check_link_status("https://example.com/unavailable")

    assert result["status_code"] is None
    assert result["error"] is not None


def test_empty_link_collection():
    result = analyzer.analyze_broken_links([])

    assert result["total_unique_links"] == 0
    assert result["healthy_links"] == 0
    assert result["broken_links"] == 0


def test_redirect_to_private_address_is_blocked(monkeypatch):
    def mock_validate(url):
        if "127.0.0.1" in url:
            raise ValueError(
                "Private or non-public IP addresses are not allowed."
            )

        return url

    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        mock_validate
    )

    monkeypatch.setattr(
        requests.Session,
        "get",
        lambda *args, **kwargs: MockResponse(
            302,
            {"Location": "http://127.0.0.1/admin"}
        )
    )

    result = analyzer.check_link_status("https://example.com/redirect")

    assert result["status_code"] is None
    assert result["error"] is not None


def test_session_does_not_use_environment_proxies(monkeypatch):
    monkeypatch.setattr(
        analyzer,
        "validate_public_destination",
        lambda url: url
    )

    original_session = requests.Session

    class MockSession(original_session):
        def __init__(self):
            super().__init__()
            self.trust_env = True

        def get(self, *args, **kwargs):
            assert self.trust_env is False
            return MockResponse(200)

    monkeypatch.setattr(
        analyzer.requests,
        "Session",
        MockSession
    )

    result = analyzer.check_link_status("https://example.com/about")

    assert result["status_code"] == 200
