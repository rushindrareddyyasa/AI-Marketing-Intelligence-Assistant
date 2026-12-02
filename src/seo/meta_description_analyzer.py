from bs4 import BeautifulSoup

MIN_DESCRIPTION_LENGTH = 70
MAX_DESCRIPTION_LENGTH = 160

def analyze_meta_description(html: str) -> dict:
    """
    Extract and analyze the HTML meta description
    Recommend description length: 70-160 characters
    """

    if not html or not html.strip():
        return {
            "meta_description": None,
            "length": 0,
            "status": 'fail',
            "message": "HTML content is empty."
        }

    soup = BeautifulSoup(html, 'html.parser')

    meta_tag = soup.find('meta', attrs={'name': lambda value: value and value.lower() == 'description'})

    if meta_tag is None:
        return {
            "meta_description": None,
            "length": 0,
            "status": 'fail',
            "message": "No <meta name='description'> tag found in HTML."
        }

    meta_description = meta_tag.get('content', '').strip()

    if not meta_description:
        return {
            "meta_description": None,
            "length": 0,
            "status": 'fail',
            "message": "<meta name='description'> tag is empty."
        }

    description_length = len(meta_description)

    if description_length < MIN_DESCRIPTION_LENGTH:
        status = 'fail'
        message = "Meta description is shorter than 70 characters."

    elif description_length > MAX_DESCRIPTION_LENGTH:
        status = 'fail'
        message = "Meta description is longer than 160 characters."

    else:
        status = 'pass'
        message = "Meta description length is within the recommended range."

    return {
        "meta_description": meta_description,
        "length": description_length,
        "status": status,
        "message": message
    }