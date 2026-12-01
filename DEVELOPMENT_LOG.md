# Development Log – AI Marketing Intelligence Assistant

## Project Information
- Project: AI Marketing Intelligence Assistant
- Audit Website: Shopify
- Language: Python 3.12
- Environment Manager: uv

## Development History

### Phase 1 – Environment Setup

**Status:** Completed

- Initialized the Python project using uv.
- Configured the Python 3.12 environment.
- Installed FastAPI, Uvicorn, Streamlit, Requests, BeautifulSoup4, Google GenAI and Pydantic.
- Installed Pytest and HTTPX for automated testing.
- Initialized and pushed the project to GitHub.

**Errors encountered:** None reported.

**Technical decisions:**
- Selected Python for the complete application.
- Selected FastAPI for the backend.
- Selected Streamlit for the frontend.
- Selected BeautifulSoup for HTML parsing.
- Selected Gemini for AI-generated recommendations.
- Selected Pytest for testing.

**Verification:** Dependency installation completed successfully. Import verification pending.

---

## Future Development Incidents

Record actual errors, unexpected behaviour, investigation, root causes, attempted solutions and verified resolutions here.

No additional incidents recorded yet.

### Incident 1 – Pytest Import Error

**Phase:** Crawler testing

**Error:**
`ModuleNotFoundError: No module named 'src'`

**What happened:**
Pytest could not import the application modules from the `src` directory during test collection.

**Investigation:**
The same `src` package was successfully imported using a normal Python command. This indicated that the application package existed and the issue was related to test import configuration.

**Root cause:**
The project root was not included in Pytest's import search path.

**Proposed solution:**
Added `pythonpath = ["."]` under `[tool.pytest.ini_options]` in `pyproject.toml`.

<!-- 
**Verification:** Pending.

**Learning:**
Python module imports can behave differently depending on how the application and test runner are launched. -->

**Verification:** Resolved successfully.

**Final result:** All 7 automated tests passed after
adding `pythonpath = ["."]` to the Pytest configuration.