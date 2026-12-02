# Development Log – AI Marketing Intelligence Assistant

## Project Information

- **Project:** AI Marketing Intelligence Assistant
- **Audit Website:** Shopify (`https://www.shopify.com/`)
- **Language:** Python 3.12
- **Environment Manager:** uv
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **AI Model:** Google Gemini
- **Testing:** Pytest and HTTPX

---

# Development History

## Phase 1 – Environment Setup

**Status:** Completed

### Work completed

- Initialized the Python project using `uv`.
- Configured the Python 3.12 environment.
- Created and activated the virtual environment.
- Installed FastAPI, Uvicorn, Streamlit, Requests, BeautifulSoup4, Google GenAI and Pydantic.
- Installed Pytest and HTTPX for automated testing.
- Installed python-dotenv for environment variable management.
- Created the initial project folder structure.
- Initialized Git and connected the GitHub remote repository.
- Created the initial commit and pushed the project to GitHub.
- Created `.env` and `.env.example` for Gemini configuration.
- Configured `.gitignore` to exclude environment files containing secrets.

### Technical decisions

- Selected Python for the complete application.
- Selected FastAPI for the backend.
- Selected Streamlit for the frontend.
- Selected BeautifulSoup for HTML parsing.
- Selected Requests for HTTP operations.
- Selected Gemini for AI-generated recommendations.
- Selected Pytest for automated testing.
- Selected uv for Python environment and dependency management.
- No database is required for the current application scope.

### Verification

- Python 3.12 environment created successfully.
- Dependencies installed successfully.
- `src` package import verified.
- Pytest version verified.
- GitHub repository initialized and pushed successfully.
- `.env` confirmed to be ignored by Git.

---

## Phase 2 – Website Crawler Development

**Status:** Completed

### Work completed

Implemented the website crawling functionality.

Files:
- `src/crawler/website_crawler.py`
- `src/crawler/site_crawler.py`

Implemented functionality:

- Website URL validation.
- HTTP and HTTPS URL support.
- Public destination validation.
- DNS resolution checks to prevent requests to private or restricted network destinations.
- HTTP request handling.
- Redirect handling with a maximum redirect limit.
- HTML content-type validation.
- Internal link extraction.
- URL normalization.
- Multi-page crawling using breadth-first search.
- Configurable maximum page count and crawl depth.
- Page prioritization to improve which pages are crawled first.

### Technical decisions

- Maximum default crawl limit: 30 pages.
- Maximum default crawl depth: 2.
- Only internal links are considered for crawling.
- Non-HTML responses are not processed as website pages.
- Redirect destinations are validated before following them.

### Verification

Crawler tests were developed and executed successfully. Additional edge cases were tested throughout implementation.

---

# Development Incidents

## Incident 1 – Pytest Import Error

**Phase:** Crawler testing

**Error:**

`ModuleNotFoundError: No module named 'src'`

### What happened

Pytest could not import application modules from the `src` directory during test collection.

### Investigation

The same `src` package was successfully imported using a normal Python command. This indicated that the application package existed and that the issue was related to the test runner's import configuration.

### Root cause

The project root was not included in Pytest's import search path.

### Fix

Added the following configuration under `[tool.pytest.ini_options]` in `pyproject.toml`:

```toml
pythonpath = ["."]
```

### Verification

All 7 crawler tests passed after the configuration change.

**Learning:** Python module imports can behave differently depending on how the application and test runner are launched.

---

## Incident 2 – Mock Response Missing close() Method

**Phase:** Crawler testing

**Error:**

A crawler test failed when `fetch_page()` attempted to close the HTTP response.

### What happened

The crawler implementation was updated to close HTTP responses after processing them. However, the test's mock response object did not implement the `close()` method.

### Investigation

The failure was caused by the test mock not matching the interface of the actual Requests response object.

### Root cause

The mock response was incomplete.

### Fix

Added a no-operation `close()` method to the mock response used in the test.

### Verification

All 15 tests passed.

**Learning:** Mock objects should implement the methods used by the actual dependency.

---

## Incident 3 – Website Crawler Prioritization

**Phase:** Multi-page crawling

### What happened

During the first live Shopify crawl, the crawler collected 30 pages and discovered 1,737 internal links. However, many of the first 30 pages were regional URLs, and the crawler reached only depths 0 and 1.

### Investigation

The breadth-first crawling approach was filling the page limit with URLs that were less useful for the intended audit.

### Root cause

The crawler did not have a mechanism to prioritize more useful website pages over regional URLs.

### Fix

Implemented `get_page_priority(url)` in `src/crawler/site_crawler.py`.

The function uses URL query parameters to assign lower priority to URLs containing `country` or `lang`.

Links are sorted before being added to the crawl queue.

### Verification

- Added 3 tests for page prioritization.
- All 18 tests passed.
- A subsequent Shopify crawl collected 30 pages.
- Discovered links increased to 2,144.
- All 30 collected pages returned HTTP 200.
- The crawler prioritized more useful business and content pages.

**Remaining limitation:** The 30-page limit was still reached using depth-1 pages, so depth-2 crawling was not substantially exercised in that run.

---

## Incident 4 – Links Not Collected at Maximum Crawl Depth

**Phase:** Multi-page crawling

### What happened

The crawler originally extracted internal links only when the current page depth was below the configured maximum depth.

### Investigation

This meant links from pages at the maximum depth were not included in the collected link information, even though those pages had been successfully fetched.

### Root cause

Link extraction and link scheduling were placed inside the same depth condition.

### Fix

Changed the crawler so that:

- Internal links are extracted from every successfully fetched page.
- Links are added to the crawl queue only when the current depth is below the maximum depth.

### Verification

Added `test_links_collected_at_max_depth`.

All 19 crawler tests passed.

---

## Incident 5 – Admin Subdomain Observation

**Phase:** Live Shopify crawling

### Observation

The live crawl showed an `admin.shopify.com` URL.

### Investigation

Inspected the internal-link extraction logic and tested it using synthetic HTML.

The diagnostic test confirmed that the extractor rejects `admin.shopify.com` when the base domain is `www.shopify.com`.

### Result

The exact reason for the URL appearing in the live crawl was not established.

No unverified root cause or production fix was claimed.

**Learning:** A live observation should be investigated before concluding that a particular implementation defect caused it.

---

## Incident 6 – Meta Description Test Data Error

**Phase:** SEO analyzer development

**Error:**

`test_long_meta_description` failed.

### What happened

The test expected a meta description to fail because it was too long.

However, the test description was only 158 characters.

### Investigation

The analyzer used the agreed maximum length of 160 characters. Therefore, the analyzer correctly returned a passing result.

### Root cause

The test data did not exceed the specified maximum length.

### Fix

Updated the test description to contain more than 160 characters.

No production code change was required.

### Verification

All 34 tests passed.

**Learning:** Test data must accurately represent the boundary conditions being tested.

---

## Incident 7 – Circular Import in Broken-Link Analyzer

**Phase:** SEO analyzer development

**Error:**

Circular import involving `validate_public_destination`.

### What happened

The broken-link analyzer initially attempted to import `validate_public_destination` from its own module.

### Investigation

The function was already implemented in the website crawler module.

### Root cause

The import referenced the wrong module.

### Fix

Corrected the import to:

```python
from src.crawler.website_crawler import validate_public_destination
```

### Verification

The broken-link analyzer tests and the complete test suite passed, reaching 45 passing tests.

---

## Incident 8 – H1 Analyzer UnboundLocalError

**Phase:** SEO analyzer development

**Error:**

`UnboundLocalError` occurred during H1 analysis.

### What happened

Some H1 analysis paths did not assign a value to the status variable.

Additionally, the H1 count was based on non-empty headings rather than all H1 elements.

### Investigation

Reviewed the analyzer's conditional branches and compared the count with the intended definition.

### Root cause

- Missing passing-status branch.
- Incorrect H1 counting logic.

### Fix

- Added the missing `else` branch for the passing condition.
- Changed `h1_count` to use the total number of H1 elements.
- Kept non-empty heading text separately in `h1_headings`.

### Verification

All 53 tests passed.

---

## Incident 9 – Canonical URL Validation

**Phase:** SEO analyzer development

**Errors:**

Two canonical analyzer tests failed.

### What happened

1. An invalid canonical value containing only `https://` was incorrectly accepted.
2. A canonical tag using uppercase `rel="CANONICAL"` was not detected.

### Investigation

The URL resolution logic used `urljoin()`, which could resolve an incomplete absolute-looking value against the page URL.

The tag lookup also did not properly handle case-insensitive `rel` values.

### Root cause

- Raw canonical URLs were not validated before relative URL resolution.
- Canonical relation matching was not case-insensitive.

### Fix

- Added validation of raw absolute URLs before resolving relative URLs.
- Changed canonical tag detection to iterate over link tags and compare `rel` tokens case-insensitively.

### Verification

All 72 tests passed.

**Known limitation:** The analyzer checks canonical URL structure and domain relationships but does not fetch the canonical destination to verify that it exists or returns HTTP 200.

---

## Incident 10 – Image Alt Text Analysis

**Phase:** SEO analyzer development

### Work completed

Implemented `src/seo/image_alt_analyzer.py`.

The analyzer reports:

- Total number of images.
- Number of images with non-empty alt text.
- Number of images with empty alt text.
- Number of images missing the alt attribute.
- Alt text coverage percentage.
- Analysis status.

### Technical decisions

- Pass: coverage greater than or equal to 90%.
- Warning: coverage greater than or equal to 70% and below 90%.
- Fail: coverage below 70%.
- Not applicable: no images found.

Empty alt attributes are reported separately because they may be intentional for decorative images, although they remain part of the total image count used for coverage.

### Verification

All 62 tests passed after this analyzer and its tests were added.

---

## Incident 11 – Deterministic SEO Scoring

**Phase:** SEO scoring engine

### Work completed

Implemented `src/seo/seo_scorer.py`.

The scoring engine uses five equally weighted metrics:

1. Page title analysis.
2. Meta description analysis.
3. Broken-link analysis.
4. H1 heading analysis.
5. Image alt text coverage.

Each metric has a maximum contribution of 20 points.

### Scoring decisions

- Title and meta description scores use page-level pass rates.
- Broken-link score is calculated using healthy and broken verified links.
- Inaccessible and unverified links are excluded from the broken-link score denominator.
- H1 scoring assigns 20 points for pass, 10 for warning and 0 for fail, averaged across applicable pages.
- Image alt scoring uses average coverage among pages containing images.
- Failed crawls are excluded.
- Not-applicable metric weights are redistributed proportionally.
- If no metrics are applicable, the overall score is unavailable.
- Canonical analysis remains a separate diagnostic and is not included in the five-metric score.

### Verification

Added 8 scoring tests.

All 80 tests passed.

**Technical decision:** SEO scores must be calculated deterministically from analyzer results. Gemini must never calculate or modify SEO scores.

---

## Incident 12 – Environment Configuration and Gemini Tests

**Phase:** AI recommendation generator

**Error:**

Two tests failed:

- Missing Gemini API key.
- Missing Gemini model configuration.

### What happened

The tests deliberately removed the relevant environment variables to verify how the generator behaves when configuration is missing.

However, `generate_recommendations()` called `load_dotenv()` internally.

This reloaded the `.env` file and restored the variables that the tests had removed.

### Investigation

Inspected the environment-loading logic and identified that configuration was being reloaded every time the recommendation generator was called.

### Root cause

Environment loading was performed inside the recommendation function rather than being handled by the application startup process.

### Fix

- Removed `load_dotenv` from `recommendation_generator.py`.
- Removed the internal `load_dotenv()` call.
- Kept configuration access through `os.getenv()`.
- Environment loading will be handled by the application startup code.

### Verification

All 7 recommendation-generator tests passed after the fix.

The complete test suite passed with:

**87 tests passed.**

**Learning:** Configuration loading and application business logic should be separated. This also makes environment-dependent behavior easier to test.

---

# Phase 3 – SEO Analyzer Development

**Status:** Completed

### Implemented analyzers

| Analyzer | File | Main functionality |
|---|---|---|
| Page title | `src/seo/title_analyzer.py` | Checks title presence and 30–60 character length |
| Meta description | `src/seo/meta_description_analyzer.py` | Checks description presence and 70–160 character length |
| Broken links | `src/seo/broken_link_analyzer.py` | Checks HTTP status, redirects and source pages |
| H1 headings | `src/seo/h1_analyzer.py` | Checks missing, single and multiple H1 headings |
| Image alt text | `src/seo/image_alt_analyzer.py` | Measures image alt text coverage |
| Canonical tags | `src/seo/canonical_analyzer.py` | Checks canonical tag presence, structure and domain |
| SEO scoring | `src/seo/seo_scorer.py` | Calculates deterministic overall SEO score |

### Verification

The analyzers were developed incrementally, with automated tests added for normal cases, missing values, invalid values and edge cases.

---

# Phase 4 – AI Recommendation Generator

**Status:** Implementation and unit testing completed

### Work completed

Created:

- `src/ai/prompt_templates.py`
- `src/ai/recommendation_generator.py`
- `tests/test_recommendation_generator.py`

Implemented:

- Gemini configuration through environment variables.
- Structured recommendation response using Pydantic.
- System instructions that restrict Gemini to verified audit findings.
- Prompt construction using JSON audit data.
- Recommendation priorities: high, medium and low.
- Recommendation fields:
  - Priority.
  - Issue.
  - Reason.
  - Recommended action.
  - Affected pages.
  - Suggested timeline.
- Handling for missing API key.
- Handling for missing model configuration.
- Handling for empty audit findings.
- Handling for API failures.
- Handling for invalid or empty Gemini responses.

### AI design decisions

- Gemini generates recommendations only.
- SEO metrics and scores come from deterministic Python logic.
- Gemini must not invent metrics, URLs or audit findings.
- Canonical issues can generate recommendations even though canonical analysis is excluded from the overall score.
- AI failures must not invalidate the SEO audit.
- The model name is configurable through the environment.

### Environment security

The `.env` file contains the actual Gemini configuration and is excluded from Git.

The `.env.example` file provides placeholders for required environment variables without exposing secrets.

### Verification

- Prompt template imports verified.
- Recommendation generator imports verified.
- Recommendation response schema verified.
- Seven recommendation-generator tests passed.
- Full test suite: **87 tests passed**.

---

# Current Project Status

| Component | Status |
|---|---|
| Python environment and dependencies | Completed |
| Git and GitHub setup | Completed |
| Website URL validation | Completed |
| HTTP fetching and redirect handling | Completed |
| Internal link extraction | Completed |
| Multi-page crawling | Completed |
| Page prioritization | Completed |
| Page title analyzer | Completed |
| Meta description analyzer | Completed |
| Broken-link analyzer | Completed |
| H1 analyzer | Completed |
| Image alt text analyzer | Completed |
| Canonical analyzer | Completed |
| Deterministic SEO scoring | Completed |
| Gemini prompt templates | Completed |
| Gemini recommendation generator | Implemented and unit tested |
| Automated tests | 87 passing |
| Main audit pipeline | Pending |
| FastAPI endpoint | Pending |
| Streamlit interface | Pending |
| End-to-end testing | Pending |
| README and assessment documentation finalization | Pending |
| RESULTS.md | Pending |
| DECISIONS.md | Pending |
| AI_USAGE.md | Pending |
| Demo video | Pending |

---

# Future Development Incidents

Record actual errors, unexpected behaviour, investigation, root causes, attempted solutions and verified resolutions here.

No additional incidents recorded after Incident 12.

**Important:** Only record incidents that actually occur. Do not add hypothetical errors or unverified root causes.

# Phase 5 — FastAPI Integration and Live Audit

## 1. FastAPI Backend

Implemented the FastAPI backend with the following endpoints:

- `GET /` — API information.
- `GET /health` — Health check.
- `POST /audit` — Execute a website SEO audit.

Implemented Pydantic request and response schemas.

Request validation includes:
- HTTP and HTTPS URLs only.
- Public network destinations only.
- Maximum pages between 1 and 100.
- Crawl depth between 0 and 5.

Environment variables are loaded during application startup.

## 2. API Testing

Created automated tests for:
- Root endpoint.
- Health endpoint.
- Successful audit requests.
- Invalid URL rejection.
- Private IP rejection.
- Invalid page limits.
- Invalid crawl depth.
- Audit validation errors.
- Audit runtime errors.

### Development Issue — Incorrect Test Mock Target

**Problem:** Three API tests initially failed because the real audit pipeline executed instead of the mocked function.

**Cause:** The API imported `run_audit` directly into `app.main`, but the tests mocked `audit_pipeline.run_audit`.

**Resolution:** Updated the test mocks to target `app.main.run_audit`.

**Result:** All 9 API tests passed.

## 3. Live Shopify Audit

Successfully executed a real website audit through the FastAPI endpoint.

**Website:** https://www.shopify.com/

Configuration:
- Maximum pages: 3
- Maximum crawl depth: 1
- Successfully crawled pages: 3
- Unique links checked: 310

### Audit Results

| Metric | Score |
|---|---:|
| Title | 6.67/20 |
| Meta Description | 20/20 |
| Broken Links | 20/20 |
| H1 Headings | 20/20 |
| Image Alt Text | 10.50/20 |
| **Overall SEO Score** | **77.17/100** |

Additional findings:
- All three pages returned HTTP 200.
- No broken links were detected among the 310 checked destinations.
- All three pages passed H1 analysis.
- All three pages passed meta description analysis.
- All three canonical URL checks passed.
- Image alt-text coverage averaged 52.49%.

### Gemini Integration

Gemini successfully generated two prioritized recommendations:

1. Improve image alt-text coverage.
2. Correct title lengths outside the recommended range.

The model received actual crawler and analyzer findings. SEO scores and metric values remained deterministic.

## 4. API Response Optimization

**Problem:** The initial live audit returned approximately 1.64 MB of JSON for three pages.

**Cause:** Raw HTML was included in the crawl section of the API response.

**Resolution:** Updated the audit pipeline to remove raw HTML from the final response while retaining:
- Page URLs.
- Crawl depth.
- HTTP status codes.
- Link counts.
- Crawl errors.
- Discovered-link count.

Raw HTML remains available internally for SEO analysis.

Added regression assertions to ensure HTML is not included in the final crawl response.

**Verification:** All pipeline and API tests passed after the change.

Note: The optimized live response size has not yet been measured.

## 5. Final Test Verification

After implementing the API and response optimization:

- Total automated tests: 101
- Passed: 101
- Failed: 0

Complete test suite execution time: 1.77 seconds.

## 6. Current Project Status

Completed:
- Website crawler.
- Five SEO metrics.
- Canonical URL diagnostics.
- Deterministic SEO scoring.
- Gemini recommendation generator.
- Main audit pipeline.
- FastAPI backend.
- Request and response validation.
- Automated unit and integration tests.
- Live Shopify audit.
- RESULTS.md documentation.

Remaining:
- Refine AI recommendation quality.
- Build the Streamlit frontend.
- Complete README and other assessment documentation.
- Prepare the demonstration video.
- Perform final end-to-end verification.

