from src.seo.meta_description_analyzer import analyze_meta_description

def test_valid_meta_description():
    dexcription = "Discover powerful tools to build your online store and grow your business with Shopify today."
    html = f"<html><head><meta name='description' content='{dexcription}'></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "pass"

def test_missing_meta_description():
    html = "<html><head></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "fail"
    assert result["meta_description"] is None

def test_empty_meta_description():
    html = "<html><head><meta name='description' content=''></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "fail"
    assert result["meta_description"] is None

def test_short_meta_description():
    description = "Short description."
    html = f"<html><head><meta name='description' content='{description}'></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "fail"
    assert result["length"] < 70

def test_long_meta_description():
    description = "A" * 161
    html = f"<html><head><meta name='description' content='{description}'></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "fail"
    assert result["length"] > 160

def test_meta_description_exactly_70_characters():
    description = "A" * 70
    html = f"<html><head><meta name='description' content='{description}'></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "pass"
    assert result["length"] == 70

def test_meta_description_exactly_160_characters():
    description = "A" * 160
    html = f"<html><head><meta name='description' content='{description}'></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "pass"
    assert result["length"] == 160    

def test_description_without_content_attribute():
    html = "<html><head><meta name='description'></head></html>"
    result = analyze_meta_description(html)
    assert result["status"] == "fail"
    assert result["meta_description"] is None