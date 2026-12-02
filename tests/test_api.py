
from fastapi.testclient import TestClient

from app.main import app
from app import main

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_successful_audit(monkeypatch):
    mock_result = {
        "website": "https://example.com",
        "crawl": {"pages_crawled": 1},
        "seo": {"overall_score": {"overall_score": 85}},
        "ai": {"status": "success", "recommendations": []},
    }

    monkeypatch.setattr(
        main,
        "run_audit",
        lambda **kwargs: mock_result,
    )

    response = client.post(
        "/audit",
        json={
            "website_url": "https://example.com",
            "max_pages": 10,
            "max_depth": 2,
        },
    )

    assert response.status_code == 200
    assert response.json() == mock_result


def test_invalid_url_rejected():
    response = client.post(
        "/audit",
        json={"website_url": "ftp://example.com"},
    )

    assert response.status_code == 422


def test_private_ip_rejected():
    response = client.post(
        "/audit",
        json={"website_url": "http://127.0.0.1"},
    )

    assert response.status_code == 422


def test_invalid_page_limit_rejected():
    response = client.post(
        "/audit",
        json={
            "website_url": "https://example.com",
            "max_pages": 101,
        },
    )

    assert response.status_code == 422


def test_invalid_crawl_depth_rejected():
    response = client.post(
        "/audit",
        json={
            "website_url": "https://example.com",
            "max_depth": 6,
        },
    )

    assert response.status_code == 422


def test_audit_value_error(monkeypatch):
    def mock_audit(**kwargs):
        raise ValueError("Invalid website URL")

    monkeypatch.setattr(
        main,
        "run_audit",
        mock_audit,
    )

    response = client.post(
        "/audit",
        json={"website_url": "https://example.com"},
    )

    assert response.status_code == 422
    assert "Invalid website URL" in response.json()["detail"]


def test_audit_runtime_error(monkeypatch):
    def mock_audit(**kwargs):
        raise RuntimeError("Website could not be reached")

    monkeypatch.setattr(
        main,
        "run_audit",
        mock_audit,
    )

    response = client.post(
        "/audit",
        json={"website_url": "https://example.com"},
    )

    assert response.status_code == 502
    assert "Website could not be reached" in response.json()["detail"]
