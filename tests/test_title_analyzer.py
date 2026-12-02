import pytest

from src.seo.title_analyzer import analyze_title

def test_valid_title():
    html = "<html><head><title>Shopify - Online Commerce Platform</title></head></html>"
    result = analyze_title(html)
    assert result["status"] == "pass"

def test_missing_title():
    html = "<html><head></head></html>"
    result = analyze_title(html)
    assert result["status"] == "fail"
    assert result["title"] is None

def test_empty_title():
    html = "<html><head><title></title></head></html>"
    result = analyze_title(html)
    assert result["status"] == "fail"
    assert result["title"] is None

def test_short_title():
    html = "<html><head><title>Shopify Store</title></head></html>"
    result = analyze_title(html)
    assert result["status"] == "fail"
    assert result["length"] < 30

def test_long_title():
    html = "<html><head><title>This is a very long page title that exceeds sixty characters it is long</title></head></html>"
    result = analyze_title(html)
    assert result["status"] == "fail"
    assert result["length"] > 60

def test_title_exactly_30_characters():
    title = "A" * 30
    html = f"<html><head><title>{title}</title></head></html>"
    result = analyze_title(html)
    assert result["status"] == "pass"
    assert result["length"] == 30

def test_title_exactly_60_characters():
    title = "A" * 60
    html = f"<html><head><title>{title}</title></head></html>"
    result = analyze_title(html)
    assert result["status"] == "pass"
    assert result["length"] == 60
