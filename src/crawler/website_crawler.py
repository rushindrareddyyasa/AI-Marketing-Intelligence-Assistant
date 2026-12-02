from urllib.parse import urljoin, urlsplit, urldefrag

from urllib.parse import urlsplit
import ipaddress
import socket

import requests
from bs4 import BeautifulSoup


def validate_public_destination(url: str) -> str:
    """
    Reject destinations that resolve to private or non-public IP addresses.
    """

    url = validate_website_url(url)
    parsed = urlsplit(url)

    try:
        port = parsed.port
    except ValueError:
        raise ValueError("Invalid website port.")

    hostname = parsed.hostname

    try:
        # Handle direct IP addresses.
        addresses = [ipaddress.ip_address(hostname)]
    except ValueError:
        try:
            results = socket.getaddrinfo(
                hostname,
                port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM
            )
            addresses = list({
                ipaddress.ip_address(result[4][0])
                for result in results
            })
        except socket.gaierror:
            raise RuntimeError("Unable to resolve website hostname.")

    if not addresses:
        raise RuntimeError("Website hostname resolved to no addresses.")

    if any(not address.is_global for address in addresses):
        raise ValueError(
            "Private or non-public network destinations are not allowed."
        )

    return url


def normalize_crawl_url(url: str) -> str:
    """
    Normalize URLs for duplicate detection during crawling.
    Query parameters and fragments are excluded from crawl identity.
    """

    url = validate_website_url(url)
    parsed = urlsplit(url)

    hostname = parsed.hostname.lower().removeprefix("www.")

    path = parsed.path or "/"

    if path != "/":
        path = path.rstrip("/") or "/"

    default_port = (
        parsed.port == 443 if parsed.scheme == "https"
        else parsed.port == 80
    )

    netloc = hostname

    if parsed.port and not default_port:
        netloc = f"{hostname}:{parsed.port}"

    return parsed._replace(
        netloc=netloc,
        path=path,
        query="",
        fragment=""
    ).geturl()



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



def fetch_page(url: str, max_redirects: int = 5) -> dict:
    """
    Fetch HTML while validating every redirect destination.
    """

    current_url = validate_public_destination(url)

    headers = {
        "User-Agent": "MarketingIntelligenceBot/1.0"
    }

    redirect_statuses = {301, 302, 303, 307, 308}
    redirect_history = []

    try:
        for _ in range(max_redirects + 1):

            response = requests.get(
                current_url,
                headers=headers,
                timeout=15,
                allow_redirects=False
            )

            if response.status_code in redirect_statuses:
                location = response.headers.get("Location")
                response.close()

                if not location:
                    raise RuntimeError(
                        "Redirect response has no Location header."
                    )

                next_url = urljoin(current_url, location)

                # Validate the destination before following it.
                next_url = validate_public_destination(next_url)

                redirect_history.append({
                    "from": current_url,
                    "to": next_url
                })

                current_url = next_url
                continue

            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type", ""
            )

            if "text/html" not in content_type.lower():
                response.close()
                raise ValueError(
                    "The requested URL does not return HTML content."
                )

            result = {
                "url": response.url,
                "status_code": response.status_code,
                "html": response.text,
                "redirect_history": redirect_history
            }

            response.close()
            return result

        raise RuntimeError("Maximum redirect limit exceeded.")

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


def extract_internal_links(html: str, base_url: str) -> list[str]:
    """
    Extract unique internal HTTP/HTTPS links from webpage HTML.

    Relative links are converted into absolute URLs.
    External links and non-web links are ignored.
    """

    if not html or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    base_url = validate_website_url(base_url)

    soup = BeautifulSoup(html, "html.parser")

    base_host = urlsplit(base_url).hostname.lower()
    base_host = base_host.removeprefix("www.")

    internal_links = set()

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()

        if not href:
            continue

        # Ignore non-web links and JavaScript links.
        if href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue

        # Convert relative URLs into absolute URLs.
        absolute_url = urljoin(base_url, href)

        # Remove fragments such as #features.
        absolute_url, _ = urldefrag(absolute_url)

        parsed_url = urlsplit(absolute_url)

        if parsed_url.scheme not in ("http", "https"):
            continue

        if not parsed_url.hostname:
            continue

        target_host = parsed_url.hostname.lower()
        target_host = target_host.removeprefix("www.")

        # Accept only links belonging to the same hostname.
        if target_host != base_host:
            continue

        # Ignore URLs containing credentials.
        if parsed_url.username or parsed_url.password:
            continue

        # Normalize the hostname and remove default ports.
        normalized_url = parsed_url._replace(
            netloc=parsed_url.hostname.lower()
        ).geturl()

        internal_links.add(normalized_url)

    return sorted(internal_links)



