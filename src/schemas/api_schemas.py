
from typing import Any

from pydantic import BaseModel, Field, field_validator

from src.crawler.website_crawler import validate_public_destination


class AuditRequest(BaseModel):
    """Validate website audit requests."""

    website_url: str = Field(
        ...,
        min_length=1,
        description="Public HTTP or HTTPS website URL to audit."
    )

    max_pages: int = Field(
        default=30,
        ge=1,
        le=100,
        description="Maximum number of pages to crawl."
    )

    max_depth: int = Field(
        default=2,
        ge=0,
        le=5,
        description="Maximum crawl depth."
    )

    @field_validator("website_url")
    @classmethod
    def validate_website(cls, value: str) -> str:
        try:
            return validate_public_destination(value)
        except (ValueError, RuntimeError) as error:
            raise ValueError(str(error)) from error


class AuditResponse(BaseModel):
    """Structured response returned by the audit API."""

    website: str
    crawl: dict[str, Any]
    seo: dict[str, Any]
    ai: dict[str, Any]
