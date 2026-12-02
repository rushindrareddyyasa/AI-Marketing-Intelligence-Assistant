from bs4 import BeautifulSoup

def analyze_image_alt(html: str) -> dict:
    """
    Analyze image alt-text coverage on a webpage.

    Rules:
    - Non-empty alt attribute: described image
    - Empty alt attribute: potentially decorative image
    - Missing alt attribute: missing alt text
    - No images: not applicable
    """

    if not html or not html.strip():
        return {
            "total_images": 0,
            "images_with_alt": 0,
            "images_with_empty_alt": 0,
            "images_missing_alt": 0,
            "alt_coverage_percentage": 0.0,
            "status": "not_applicable",
            "message": "No HTML content available."
        }

    soup = BeautifulSoup(html, "html.parser")
    images = soup.find_all("img")

    total_images = len(images)

    if total_images == 0:
        return {
            "total_images": 0,
            "images_with_alt": 0,
            "images_with_empty_alt": 0,
            "images_missing_alt": 0,
            "alt_coverage_percentage": 0.0,
            "status": "not_applicable",
            "message": "No images found on the page."
        }

    images_with_alt = 0
    images_with_empty_alt = 0
    images_missing_alt = 0

    for image in images:
        if not image.has_attr("alt"):
            images_missing_alt += 1
        
        elif image.get("alt", "").strip():
            images_with_alt += 1
        
        else:
            images_with_empty_alt += 1

    coverage = (images_with_alt / total_images) * 100
    coverage = round(coverage, 2)

    if coverage >= 90:
        status = "pass"
        message = "Image alt-text coverage is good."

    elif coverage >= 70:
        status = "warning"
        message = "Image alt-text coverage needs improvement"
    
    else:
        status = "fail"
        message = "Image alt-text coverage is poor."
    
    return {
        "total_images": total_images,
        "images_with_alt": images_with_alt,
        "images_with_empty_alt": images_with_empty_alt,
        "images_missing_alt": images_missing_alt,
        "alt_coverage_percentage": coverage,
        "status": status,
        "message": message
    }
