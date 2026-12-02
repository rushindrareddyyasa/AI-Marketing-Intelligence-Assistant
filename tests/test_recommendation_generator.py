
from unittest.mock import MagicMock

from src.ai import recommendation_generator as generator


def sample_recommendation():
    return {
        "priority": "high",
        "issue": "Missing meta descriptions",
        "reason": "Several pages lack meaningful descriptions.",
        "recommended_action": "Write unique meta descriptions between 70 and 160 characters.",
        "affected_pages": ["https://example.com/products"],
        "suggested_timeline": "Day 1-2"
    }


def mock_environment(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")


def test_successful_recommendation(monkeypatch):
    mock_environment(monkeypatch)

    mock_client = MagicMock()

    mock_response = MagicMock()
    mock_response.parsed = generator.RecommendationResponse(
        recommendations=[sample_recommendation()]
    )

    mock_client.models.generate_content.return_value = mock_response

    monkeypatch.setattr(
        generator.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = generator.generate_recommendations({
        "overall_score": 75,
        "issues": ["Missing meta descriptions"]
    })

    assert result["status"] == "success"
    assert len(result["recommendations"]) == 1
    assert result["recommendations"][0]["priority"] == "high"


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_MODEL", "test-model")

    result = generator.generate_recommendations({"issues": ["Test"]})

    assert result["status"] == "unavailable"
    assert "API key" in result["error"]


def test_missing_model(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

    result = generator.generate_recommendations({"issues": ["Test"]})

    assert result["status"] == "unavailable"
    assert "model" in result["error"]


def test_empty_audit_findings(monkeypatch):
    mock_environment(monkeypatch)

    result = generator.generate_recommendations({})

    assert result["status"] == "unavailable"
    assert result["recommendations"] == []


def test_gemini_api_failure(monkeypatch):
    mock_environment(monkeypatch)

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception(
        "API connection failed"
    )

    monkeypatch.setattr(
        generator.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = generator.generate_recommendations({
        "issues": ["Missing titles"]
    })

    assert result["status"] == "unavailable"
    assert result["recommendations"] == []
    assert "Unable to generate" in result["error"]


def test_empty_gemini_response(monkeypatch):
    mock_environment(monkeypatch)

    mock_client = MagicMock()

    mock_response = MagicMock()
    mock_response.parsed = None

    mock_client.models.generate_content.return_value = mock_response

    monkeypatch.setattr(
        generator.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = generator.generate_recommendations({
        "issues": ["Missing titles"]
    })

    assert result["status"] == "unavailable"
    assert result["recommendations"] == []


def test_invalid_gemini_response(monkeypatch):
    mock_environment(monkeypatch)

    mock_client = MagicMock()

    mock_response = MagicMock()
    mock_response.parsed = {
        "recommendations": [
            {
                "priority": "urgent",
                "issue": "",
                "reason": "Test",
                "recommended_action": "Test",
                "affected_pages": [],
                "suggested_timeline": "Day 1"
            }
        ]
    }

    mock_client.models.generate_content.return_value = mock_response

    monkeypatch.setattr(
        generator.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = generator.generate_recommendations({
        "issues": ["Missing titles"]
    })

    assert result["status"] == "unavailable"
    assert result["recommendations"] == []
