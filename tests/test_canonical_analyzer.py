
from src.seo.canonical_analyzer import analyze_canonical


PAGE_URL = "https://www.example.com/products/shoes"


def test_valid_same_domain_canonical():
    html = """
    <html>
        <head>
            <link rel="canonical"
                  href="https://www.example.com/products/shoes">
        </head>
    </html>
    """

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "pass"
    assert result["canonical_count"] == 1
    assert result["canonical_url"] == PAGE_URL


def test_missing_canonical():
    html = "<html><head><title>Test</title></head></html>"

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "fail"
    assert result["canonical_count"] == 0


def test_empty_canonical():
    html = '<link rel="canonical" href="">'

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "fail"
    assert result["canonical_url"] is None


def test_external_domain_canonical():
    html = """
    <link rel="canonical"
          href="https://another.com/products/shoes">
    """

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "warning"
    assert result["canonical_url"] == "https://another.com/products/shoes"


def test_multiple_canonical_tags():
    html = """
    <link rel="canonical" href="https://www.example.com/page1">
    <link rel="canonical" href="https://www.example.com/page2">
    """

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "warning"
    assert result["canonical_count"] == 2


def test_invalid_canonical_url():
    html = '<link rel="canonical" href="https://">'

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "fail"


def test_relative_canonical_url():
    html = '<link rel="canonical" href="/products/shoes">'

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "pass"
    assert result["canonical_url"] == PAGE_URL


def test_empty_html():
    result = analyze_canonical("", PAGE_URL)

    assert result["status"] == "fail"
    assert result["canonical_count"] == 0


def test_canonical_rel_case_insensitive():
    html = """
    <link rel="CANONICAL"
          href="https://www.example.com/products/shoes">
    """

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "pass"


def test_canonical_without_href():
    html = '<link rel="canonical">'

    result = analyze_canonical(html, PAGE_URL)

    assert result["status"] == "fail"
    assert result["canonical_url"] is None
