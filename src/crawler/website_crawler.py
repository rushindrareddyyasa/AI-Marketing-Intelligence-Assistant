
from urllib.parse import urlsplit
import ipaddress

import requests
from bs4 import BeautifulSoup


def validate_website_url(url: str) -> str:
    """
    Validate and normalize a website URL.
    Only HTTP and HTTPS URLs are accepted.
    """

    if not isinstance(url, str) or not url.strip():
        raise ValueError("Website URL cannot be empty.")

    url = url.strip()

    if any(char.isspace() for char in url):
        raise ValueError("Website URL cannot contain spaces.")

    if "://" not in url:
        url = f"https://{url}"

    parsed_url = urlsplit(url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed_url.hostname:
        raise ValueError("Invalid website URL: hostname is missing.")

    if parsed_url.username or parsed_url.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed_url.hostname

    if hostname.lower() == "localhost":
        raise ValueError("Localhost URLs are not allowed.")

    try:
        ip = ipaddress.ip_address(hostname)

        if not ip.is_global:
            raise ValueError("Private or non-public IP addresses are not allowed.")

    except ValueError as error:
        if "not allowed" in str(error):
            raise

        # A hostname that is not an IP address is acceptable here.

    return url


def fetch_page(url: str) -> dict:
    """
    Fetch a webpage and return its HTML content.
    """

    url = validate_website_url(url)

    headers = {
        "User-Agent": "MarketingIntelligenceBot/1.0"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            raise ValueError("The requested URL does not return HTML content.")

        return {
            "url": response.url,
            "status_code": response.status_code,
            "html": response.text
        }

    except requests.exceptions.Timeout:
        raise RuntimeError("Website request timed out.")

    except requests.exceptions.ConnectionError:
        raise RuntimeError("Unable to connect to the website.")

    except requests.exceptions.HTTPError as error:
        raise RuntimeError(f"Website returned an HTTP error: {error}")


def parse_html(html: str) -> BeautifulSoup:
    """
    Parse webpage HTML using BeautifulSoup.
    """

    if not html or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    return BeautifulSoup(html, "html.parser")
