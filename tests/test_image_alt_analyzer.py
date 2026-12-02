
from src.seo.image_alt_analyzer import analyze_image_alt


def test_all_images_have_alt():
    html = """
    <img src="image1.jpg" alt="Blue shoes">
    <img src="image2.jpg" alt="Running shoes">
    """

    result = analyze_image_alt(html)

    assert result["total_images"] == 2
    assert result["images_with_alt"] == 2
    assert result["alt_coverage_percentage"] == 100.0
    assert result["status"] == "pass"


def test_some_images_missing_alt():
    html = """
    <img src="image1.jpg" alt="Blue shoes">
    <img src="image2.jpg">
    """

    result = analyze_image_alt(html)

    assert result["images_with_alt"] == 1
    assert result["images_missing_alt"] == 1
    assert result["alt_coverage_percentage"] == 50.0
    assert result["status"] == "fail"


def test_empty_alt_attributes():
    html = """
    <img src="image1.jpg" alt="Blue shoes">
    <img src="image2.jpg" alt="">
    <img src="image3.jpg" alt="   ">
    """

    result = analyze_image_alt(html)

    assert result["images_with_alt"] == 1
    assert result["images_with_empty_alt"] == 2
    assert result["images_missing_alt"] == 0


def test_all_images_missing_alt():
    html = """
    <img src="image1.jpg">
    <img src="image2.jpg">
    """

    result = analyze_image_alt(html)

    assert result["images_missing_alt"] == 2
    assert result["alt_coverage_percentage"] == 0.0
    assert result["status"] == "fail"


def test_no_images():
    html = "<html><body><p>No images here.</p></body></html>"

    result = analyze_image_alt(html)

    assert result["total_images"] == 0
    assert result["status"] == "not_applicable"


def test_empty_html():
    result = analyze_image_alt("")

    assert result["total_images"] == 0
    assert result["status"] == "not_applicable"


def test_exactly_90_percent_coverage():
    html = "".join(
        f'<img src="image{i}.jpg" alt="Description {i}">'
        for i in range(9)
    )
    html += '<img src="image10.jpg">'

    result = analyze_image_alt(html)

    assert result["alt_coverage_percentage"] == 90.0
    assert result["status"] == "pass"


def test_exactly_70_percent_coverage():
    html = "".join(
        f'<img src="image{i}.jpg" alt="Description {i}">'
        for i in range(7)
    )
    html += "".join(
        f'<img src="image{i}.jpg">'
        for i in range(3)
    )

    result = analyze_image_alt(html)

    assert result["alt_coverage_percentage"] == 70.0
    assert result["status"] == "warning"


def test_nested_html_and_unusual_attributes():
    html = """
    <html>
        <body>
            <img loading="lazy" data-id="123"
                 src="image.jpg" alt="  <not literal> Blue shoes  ">
        </body>
    </html>
    """

    result = analyze_image_alt(html)

    assert result["images_with_alt"] == 1
    assert result["alt_coverage_percentage"] == 100.0
    assert result["status"] == "pass"
