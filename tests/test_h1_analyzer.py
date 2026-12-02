from src.seo.h1_analyzer import analyze_h1

def test_single_h1():
    html = "<html><head><title>Test</title></head><body><h1>Best Running Shoes</h1></body></html>"
    result = analyze_h1(html)
    assert result["status"] == "pass"
    assert result["h1_count"] == 1
    assert result["h1_headings"] == ["Best Running Shoes"]

def test_no_h1():
    html = "<html><body><h2>Welcome</h2></body></html>"

    result = analyze_h1(html)

    assert result["h1_count"] == 0
    assert result["status"] == "fail"

def  test_empty_h1():
    html ="<html><body><h1></h1></body></html>"
    result = analyze_h1(html)
    assert result["status"] == "fail"
    assert result["h1_count"] == 1
    assert result["h1_headings"] == []

def test_multiple_h1():
    html = "<html><body><h1>Running Shoes</h1><h1>Best Shoes for Begineers</h1></body></html>"
    result = analyze_h1(html)
    assert result["status"] == "warning"
    assert result["h1_count"] == 2
    assert result["h1_headings"] == ["Running Shoes", "Best Shoes for Begineers"]

    
def test_h1_with_nested_html():
    html = "<html><body><h1>Best <span>Running</span> Shoes</h1></body></html>"
    result = analyze_h1(html)
    assert result["status"] == "pass"
    assert result["h1_headings"] == ["Best Running Shoes"]

def test_h1_with_whitespace_only():
    html = "<html><body><h1>     </h1></body></html>"
    result = analyze_h1(html)
    assert result["status"] == "fail"
    assert result["h1_headings"] == []

def test_empty_html():
    result = analyze_h1("")
    assert result["status"] == "fail"
    assert result["h1_count"] == 0

def test_multiple_h1_with_one_empty():
    html = "<html><body><h1>Best Running Shoes</h1><h1></h1></body></html>"
    result = analyze_h1(html)
    assert result["status"] == "warning"
    assert result["h1_count"] == 2
    assert result["h1_headings"] == ["Best Running Shoes"]

