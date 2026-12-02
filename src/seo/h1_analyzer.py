
from bs4 import BeautifulSoup


def analyze_h1(html: str) -> dict:
    """
    Analyze H1 headings on a webpage.

    Rules:
    - Exactly one H1 element with meaningful text: pass
    - Multiple H1 elements: warning
    - No non-empty H1: fail
    """

    if not html or not html.strip():
        return {
            "h1_count": 0,
            "h1_headings": [],
            "status": "fail",
            "message": "HTML content is empty."
        }

    soup = BeautifulSoup(html, "html.parser")
    h1_elements = soup.find_all("h1")

    # Extract meaningful text, ignoring empty headings.
    h1_headings = [
        heading.get_text(" ", strip=True)
        for heading in h1_elements
        if heading.get_text(" ", strip=True)
    ]

    total_count = len(h1_elements)
    non_empty_count = len(h1_headings)

    if non_empty_count == 0:
        status = "fail"
        message = "No non-empty H1 heading found."

    elif total_count > 1:
        status = "warning"
        message = f"Multiple H1 elements found ({total_count})."

    else:
        status = "pass"
        message = "Exactly one non-empty H1 heading found."

    return {
        "h1_count": total_count,
        "h1_headings": h1_headings,
        "status": status,
        "message": message
    }
