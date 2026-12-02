
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup


def analyze_canonical(html: str, page_url: str) -> dict:
    """
    Analyze the canonical URL of a webpage.

    Rules:
    - One valid same-domain canonical: pass
    - Missing canonical: fail
    - Empty or invalid canonical: fail
    - External-domain canonical: warning
    - Multiple canonical tags: warning
    """

    if not html or not html.strip():
        return {
            "canonical_url": None,
            "canonical_count": 0,
            "status": "fail",
            "message": "HTML content is empty."
        }

    soup = BeautifulSoup(html, "html.parser")

    # Find canonical tags, ignoring case in the rel attribute.
    canonical_tags = []

    for tag in soup.find_all("link"):
        rel_values = tag.get("rel", [])

        if isinstance(rel_values, str):
            rel_values = rel_values.split()

        if any(
            str(value).lower() == "canonical"
            for value in rel_values
        ):
            canonical_tags.append(tag)

    canonical_count = len(canonical_tags)

    if canonical_count == 0:
        return {
            "canonical_url": None,
            "canonical_count": 0,
            "status": "fail",
            "message": "Canonical tag is missing."
        }

    if canonical_count > 1:
        return {
            "canonical_url": None,
            "canonical_count": canonical_count,
            "status": "warning",
            "message": "Multiple canonical tags found."
        }

    raw_canonical = canonical_tags[0].get("href", "").strip()

    if not raw_canonical:
        return {
            "canonical_url": None,
            "canonical_count": canonical_count,
            "status": "fail",
            "message": "Canonical URL is empty."
        }

    try:
        # Validate the raw URL before resolving relative URLs.
        raw_parsed = urlsplit(raw_canonical)

        if raw_parsed.scheme:
            if (
                raw_parsed.scheme.lower() not in {"http", "https"}
                or not raw_parsed.hostname
            ):
                raise ValueError("Invalid canonical URL.")

            raw_parsed.port

        canonical_url = urljoin(page_url, raw_canonical)
        parsed_canonical = urlsplit(canonical_url)
        parsed_page = urlsplit(page_url)

        if (
            parsed_canonical.scheme not in {"http", "https"}
            or not parsed_canonical.hostname
            or parsed_canonical.username
            or parsed_canonical.password
        ):
            raise ValueError("Invalid canonical URL.")

        parsed_canonical.port

        if (
            parsed_page.scheme not in {"http", "https"}
            or not parsed_page.hostname
        ):
            raise ValueError("Invalid page URL.")

    except ValueError:
        return {
            "canonical_url": None,
            "canonical_count": canonical_count,
            "status": "fail",
            "message": "Canonical URL is invalid."
        }

    canonical_domain = (
        parsed_canonical.hostname.lower().removeprefix("www.")
    )

    page_domain = (
        parsed_page.hostname.lower().removeprefix("www.")
    )

    if canonical_domain != page_domain:
        status = "warning"
        message = "Canonical URL points to an external domain."
    else:
        status = "pass"
        message = "Valid same-domain canonical URL found."

    return {
        "canonical_url": canonical_url,
        "canonical_count": canonical_count,
        "status": status,
        "message": message
    }
