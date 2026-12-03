
from concurrent.futures import ThreadPoolExecutor
from threading import Lock, local
from urllib.parse import urljoin

import requests

from src.crawler.website_crawler import validate_public_destination


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_WORKERS = 5
REQUEST_TIMEOUT = 10

REDIRECT_STATUSES = {301, 302, 303, 307, 308}

_worker_local = local()


# --------------------------------------------------
# HTTP SESSION MANAGEMENT
# --------------------------------------------------

def _create_session() -> requests.Session:
    """
    Create an HTTP session with environment proxies disabled.
    """

    session = requests.Session()
    session.trust_env = False

    return session


def _get_session() -> requests.Session:
    """
    Return the current worker's reusable HTTP session.
    """

    session = getattr(_worker_local, "session", None)

    if session is None:
        session = _create_session()
        _worker_local.session = session

    return session


def _worker_check_link(url, sessions, sessions_lock):
    """
    Execute a link check using a session owned by the current worker.
    """

    session = getattr(_worker_local, "session", None)

    if session is None:
        session = _create_session()
        _worker_local.session = session

        with sessions_lock:
            sessions.append(session)

    _worker_local.reuse_session = True

    try:
        return check_link_status(url)

    finally:
        _worker_local.reuse_session = False


# --------------------------------------------------
# LINK STATUS CHECKING
# --------------------------------------------------

def check_link_status(url: str, max_redirects: int = 5) -> dict:
    """
    Check a URL using GET and manually validate redirect destinations.

    When running inside the concurrent analyzer, the worker's HTTP
    session is reused. Standalone calls create and close their own session.
    """

    redirect_history = []
    current_url = url

    reuse_session = getattr(
        _worker_local,
        "reuse_session",
        False
    )

    session = (
        _get_session()
        if reuse_session
        else _create_session()
    )

    try:
        current_url = validate_public_destination(current_url)

        for _ in range(max_redirects + 1):

            response = session.get(
                current_url,
                headers={
                    "User-Agent": "MarketingIntelligenceBot/1.0"
                },
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True
            )

            try:
                status_code = response.status_code

                if status_code in REDIRECT_STATUSES:
                    location = response.headers.get("Location")

                    if not location:
                        return {
                            "url": url,
                            "final_url": current_url,
                            "status_code": status_code,
                            "redirect_history": redirect_history,
                            "error": (
                                "Redirect response has no Location header."
                            )
                        }

                    if len(redirect_history) >= max_redirects:
                        return {
                            "url": url,
                            "final_url": current_url,
                            "status_code": status_code,
                            "redirect_history": redirect_history,
                            "error": (
                                f"Exceeded maximum redirects ({max_redirects})."
                            )
                        }

                    next_url = urljoin(current_url, location)

                    # Validate every redirect destination.
                    next_url = validate_public_destination(next_url)

                    redirect_history.append({
                        "from": current_url,
                        "to": next_url
                    })

                    current_url = next_url
                    continue

                return {
                    "url": url,
                    "final_url": current_url,
                    "status_code": status_code,
                    "redirect_history": redirect_history,
                    "error": None
                }

            finally:
                response.close()

    except (
        requests.exceptions.RequestException,
        ValueError,
        RuntimeError
    ) as error:

        return {
            "url": url,
            "final_url": current_url,
            "status_code": None,
            "redirect_history": redirect_history,
            "error": str(error)
        }

    finally:
        # Worker sessions stay open for reuse until the executor finishes.
        if not reuse_session:
            session.close()

    return {
        "url": url,
        "final_url": current_url,
        "status_code": None,
        "redirect_history": redirect_history,
        "error": "Unexpected error occurred."
    }


# --------------------------------------------------
# BROKEN LINK ANALYSIS
# --------------------------------------------------

def analyze_broken_links(pages: list[dict]) -> dict:
    """
    Analyze unique internal links concurrently.

    Uses a maximum of five workers and preserves all source pages
    associated with each unique destination.

    HTTP 403 responses are reported separately as inaccessible.
    They are still included in the total 4xx count.
    """

    link_sources = {}

    # Collect unique URLs and all pages that reference each URL.
    for page in pages:

        source_url = page.get("url")

        for link in page.get("links", []):

            if link not in link_sources:
                link_sources[link] = set()

            if source_url:
                link_sources[link].add(source_url)

    broken_link_details = []
    inaccessible_link_details = []
    unverified_link_details = []

    healthy_links = 0
    broken_links = 0
    inaccessible_links = 0
    unverified_links = 0

    status_4xx_count = 0
    status_5xx_count = 0

    # Preserve the original order of unique destinations.
    unique_urls = list(link_sources.keys())

    # Store worker-owned sessions for cleanup.
    worker_sessions = []
    sessions_lock = Lock()

    try:
        if unique_urls:
            worker_count = min(
                MAX_WORKERS,
                len(unique_urls)
            )

            with ThreadPoolExecutor(
                max_workers=worker_count
            ) as executor:

                results = executor.map(
                    lambda url: _worker_check_link(
                        url,
                        worker_sessions,
                        sessions_lock
                    ),
                    unique_urls
                )

                for url, result in zip(unique_urls, results):

                    status_code = result["status_code"]

                    detail = {
                        "url": url,
                        "status_code": status_code,
                        "final_url": result["final_url"],
                        "source_pages": sorted(link_sources[url]),
                        "redirect_history": result["redirect_history"],
                        "error": result["error"]
                    }

                    if status_code is None:
                        unverified_links += 1
                        unverified_link_details.append(detail)

                    elif 200 <= status_code < 300:
                        healthy_links += 1

                    elif status_code == 403:
                        inaccessible_links += 1
                        status_4xx_count += 1
                        inaccessible_link_details.append(detail)

                    elif 400 <= status_code < 500:
                        broken_links += 1
                        status_4xx_count += 1
                        broken_link_details.append(detail)

                    elif 500 <= status_code < 600:
                        broken_links += 1
                        status_5xx_count += 1
                        broken_link_details.append(detail)

                    else:
                        unverified_links += 1
                        unverified_link_details.append(detail)

    finally:
        # Close all sessions after concurrent checking finishes.
        for session in worker_sessions:
            session.close()

    return {
        "total_unique_links": len(link_sources),
        "healthy_links": healthy_links,
        "broken_links": broken_links,
        "inaccessible_links": inaccessible_links,
        "unverified_links": unverified_links,
        "status_4xx_count": status_4xx_count,
        "status_5xx_count": status_5xx_count,
        "broken_link_details": broken_link_details,
        "inaccessible_link_details": inaccessible_link_details,
        "unverified_link_details": unverified_link_details
    }
