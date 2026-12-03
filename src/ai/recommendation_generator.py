
import os
from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError

from src.ai.prompt_templates import (
    SYSTEM_INSTRUCTION,
    build_recommendation_prompt
)


class Recommendation(BaseModel):
    priority: Literal["high", "medium", "low"]
    issue: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    recommended_action: str = Field(min_length=1)
    affected_pages: list[str]
    suggested_timeline: str = Field(min_length=1)


class RecommendationResponse(BaseModel):
    recommendations: list[Recommendation]


def generate_recommendations(audit_data: dict) -> dict:
    """
    Generate prioritized SEO recommendations using Gemini.

    Returns recommendations separately from the SEO score.
    """

    # Read environment variables supplied by the application startup.
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL")

    if not api_key:
        return {
            "status": "unavailable",
            "recommendations": [],
            "error": "Gemini API key is not configured."
        }

    if not model_name:
        return {
            "status": "unavailable",
            "recommendations": [],
            "error": "Gemini model is not configured."
        }

    if not isinstance(audit_data, dict) or not audit_data:
        return {
            "status": "unavailable",
            "recommendations": [],
            "error": "No SEO audit findings were provided."
        }

    client = None

    try:
        # Disable environment-based proxy configuration for Gemini.
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                client_args={
                    "trust_env": False
                }
            )
        )

        response = client.models.generate_content(
            model=model_name,
            contents=build_recommendation_prompt(audit_data),
            config={
                "system_instruction": SYSTEM_INSTRUCTION,
                "response_mime_type": "application/json",
                "response_schema": RecommendationResponse
            }
        )

        if not response.parsed:
            return {
                "status": "unavailable",
                "recommendations": [],
                "error": "Gemini returned an empty or invalid response."
            }

        parsed_response = RecommendationResponse.model_validate(
            response.parsed
        )

        return {
            "status": "success",
            "recommendations": [
                item.model_dump()
                for item in parsed_response.recommendations
            ],
            "error": None
        }

    except ValidationError:
        return {
            "status": "unavailable",
            "recommendations": [],
            "error": (
                "Gemini returned data that did not match "
                "the required schema."
            )
        }

    except Exception as error:
        print(
            f"Gemini recommendation error: "
            f"{type(error).__name__}: {error}"
        )

        return {
            "status": "unavailable",
            "recommendations": [],
            "error": "Unable to generate recommendations using Gemini."
        }

    finally:
        if client is not None:
            client.close()
