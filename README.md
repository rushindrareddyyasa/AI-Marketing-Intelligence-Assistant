# AI Marketing Intelligence Assistant

A Python application that crawls public website pages, audits five SEO metrics, calculates a transparent SEO score, and uses Google Gemini to turn verified findings into prioritized marketing actions.

## Features
- Multi-page internal website crawling with configurable page and depth limits.
- Title and meta-description extraction and character-length checks.
- Broken internal-link detection with source-page details.
- H1 structure, image alt-text coverage, and canonical-tag analysis.
- Deterministic SEO scoring; Gemini does not calculate metric values or the score.
- FastAPI JSON API and Streamlit dashboard.
- Audit results remain available if Gemini recommendations fail.

## Technology stack
| Area | Technology |
|---|---|
| Language | Python 3.12 |
| Environment/dependencies | uv |
| API | FastAPI, Uvicorn |
| UI | Streamlit |
| HTTP and HTML | Requests, BeautifulSoup |
| LLM | Google Gemini (`google-genai`) |
| Validation | Pydantic |
| Tests | Pytest, HTTPX |

No database is used; audits are generated on request.

## Project structure
```text
AI-Marketing-Intelligence-Assistant/
├── app/
│   ├── main.py
│   └── streamlit_app.py
├── src/
│   ├── crawler/
│   ├── seo/
│   ├── ai/
│   ├── core/
│   └── schemas/
├── demo/
│   └── SEO_Analysis.mp4/
├── tests/
├── .env.example
├── pyproject.toml
├── uv.lock
├── README.md
├── RESULTS.md
├── DECISIONS.md
└── AI_USAGE.md
```

## Prerequisites
- Python 3.12
- `uv`
- Gemini API key (for AI recommendations)

## Setup
```bash
git clone https://github.com/rushindrareddyyasa/AI-Marketing-Intelligence-Assistant.git
cd AI-Marketing-Intelligence-Assistant
uv sync
cp .env.example .env
```

Edit `.env` with your own credentials:
```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model_name
```
Keep `.env` private. It is ignored by Git. Never commit API keys or credentials.

## Run the application

Terminal 1 — FastAPI:
```bash
uv run uvicorn app.main:app --reload
```
API base URL: `http://127.0.0.1:8000`

- `GET /` — API information
- `GET /health` — health check
- `POST /audit` — run an audit
- `http://127.0.0.1:8000/docs` — interactive API documentation

Terminal 2 — Streamlit:
```bash
uv run streamlit run app/streamlit_app.py
```
Open the local URL printed by Streamlit, enter a public website URL, configure crawl limits, and run the audit.

## API example
`POST http://127.0.0.1:8000/audit`
```json
{
  "website_url": "https://www.shopify.com/",
  "max_pages": 5,
  "max_depth": 1
}
```
The structured response includes `website`, `crawl`, `seo`, and `ai` sections. Invalid input receives a clear validation response.

## Metrics and scoring
The five scored metrics are:
1. Title length: 30–60 characters.
2. Meta description length: 70–160 characters.
3. Broken internal links: confirmed HTTP 4xx/5xx destinations, including source pages.
4. H1 structure: exactly one non-empty H1 passes; missing fails; multiple are flagged.
5. Image alt coverage: percentage of images with a non-empty alt attribute on pages containing images.

Each applicable metric contributes up to 20 points. Non-applicable metrics have their weight redistributed across applicable metrics. If no metric can be evaluated, the score is unavailable, not zero. Canonical tags are reported as an additional diagnostic and are not part of the five-metric score.

Inaccessible and unverified link checks are kept distinct from confirmed broken links. Empty alt text may be correct for decorative images and needs contextual review.

## Tests
```bash
uv run pytest -v
```
The test suite covers URL validation, crawling, SEO analyzers, scoring, API behavior, recommendation generation, and edge cases.

## Architecture
1. FastAPI validates the submitted URL and crawl settings.
2. The crawler fetches pages and discovers internal links within configured limits.
3. SEO analyzers inspect titles, descriptions, links, H1 headings, image alt attributes, and canonical tags.
4. The scoring module calculates the five-metric score from analyzer results.
5. Gemini receives verified findings and generates recommendations only.
6. FastAPI returns structured JSON; Streamlit displays the audit.

## Limitations
- The crawler analyzes returned HTML and does not execute JavaScript to render client-side content.
- Results are limited by configured page and depth limits.
- Rate limits, blocks, DNS failures, and transient network errors can lead to inaccessible or unverified results.
- Alt coverage is a structural measure, not a judgment of alt-text quality or whether an image is decorative.
- The score is a project-specific indicator, not a search-engine ranking prediction.
- Gemini recommendations are advisory and require human review.
