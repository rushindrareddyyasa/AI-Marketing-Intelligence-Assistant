from bs4 import BeautifulSoup

MIN_TITLE_LENGTH = 30
MAX_TITLE_LENGTH = 60

def analyze_title(html: str) -> dict:
    """
    Extract and anlyasze the HTML page title
    Recommend title length: 30-60 characters
    """

    if not html or not html.strip():
        return {
            "title": None,
            "length": 0,
            "status": 'fail',
            "message": "HTML content is empty."
        }

    soup = BeautifulSoup(html, 'html.parser')

    title_tag = soup.find('title')

    if title_tag is None:
        return {
            "title": None,
            "length": 0,
            "status": 'fail',
            "message": "No <title> tag found in HTML."
        }

    title = title_tag.get_text(strip=True)

    if not title:
        return{
            "title": None,
            "length": 0,
            "status": 'fail',
            "message": "<title> tag is empty."
        }

    title_length = len(title)

    if title_length < MIN_TITLE_LENGTH:
        status = 'fail'
        message = "Title is shorter than 30 characters."

    elif title_length > MAX_TITLE_LENGTH:
        status = 'fail'
        message = "Title is longer than 60 characters."

    else:
        status = 'pass'
        message = "Title length is within the recommended range."

    return {
        "title": title,
        "length": title_length,
        "status": status,
        "message": message
    }