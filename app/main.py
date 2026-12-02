
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from src.core.audit_pipeline import run_audit
from src.schemas.api_schemas import AuditRequest, AuditResponse


# Load environment variables once when the application starts.
load_dotenv()

app = FastAPI(
    title="AI Marketing Intelligence Assistant",
    description="An AI-powered website SEO auditing and marketing intelligence API.",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "AI Marketing Intelligence Assistant API is running.",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/audit", response_model=AuditResponse)
def audit_website(request: AuditRequest):
    """
    Run a complete SEO audit for a public website.
    """

    try:
        result = run_audit(
            website_url=request.website_url,
            max_pages=request.max_pages,
            max_depth=request.max_depth,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Website audit could not be completed: {error}",
        ) from error
