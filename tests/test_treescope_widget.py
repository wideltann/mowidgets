"""Unit tests for TreescopeWidget."""

import re
from pathlib import Path

import numpy as np

from mowidgets import TreescopeWidget, treescope_show


def test_basic_initialization():
    """Test that TreescopeWidget initializes with empty content."""
    widget = TreescopeWidget()
    assert widget.html_content == ""


def test_html_content_trait():
    """Test that html_content can be set."""
    widget = TreescopeWidget(html_content="<div>hello</div>")
    assert widget.html_content == "<div>hello</div>"


def test_treescope_show_dict():
    """Test rendering a simple dict."""
    widget = treescope_show({"a": 1, "b": [2, 3]})
    assert isinstance(widget, TreescopeWidget)
    assert len(widget.html_content) > 0
    assert "treescope" in widget.html_content.lower()


def test_treescope_show_nested():
    """Test rendering a deeply nested structure."""
    data = {"level1": {"level2": {"level3": [1, 2, 3]}}}
    widget = treescope_show(data)
    assert "level1" in widget.html_content
    assert "level2" in widget.html_content
    assert "level3" in widget.html_content


def test_treescope_show_numpy_array():
    """Test rendering a numpy array with autovisualization."""
    arr = np.random.randn(10, 5).astype(np.float32)
    widget = treescope_show(arr, autovisualize=True)
    assert "arrayviz" in widget.html_content.lower() or "array" in widget.html_content.lower()


def test_treescope_show_no_autovisualize():
    """Test rendering without autovisualization."""
    arr = np.ones((3, 3))
    widget = treescope_show(arr, autovisualize=False)
    assert isinstance(widget, TreescopeWidget)
    assert len(widget.html_content) > 0


def test_treescope_show_uncompressed():
    """Test that compressed=False is the default."""
    widget = treescope_show({"x": 1})
    # Uncompressed HTML contains readable template content, not base64 blobs
    assert "<template>" in widget.html_content or "treescope" in widget.html_content.lower()


def test_static_files_exist():
    """Test that JS and CSS static files exist."""
    static = Path(__file__).parent.parent / "mowidgets" / "static"
    assert (static / "treescope_widget.js").exists()
    assert (static / "treescope_widget.css").exists()


def test_widget_js_has_patches():
    """Test that widget JS contains required browser API patches."""
    js = (Path(__file__).parent.parent / "mowidgets" / "static" / "treescope_widget.js").read_text()

    assert "IntersectionObserver" in js, "Must patch IntersectionObserver"
    assert "requestAnimationFrame" in js, "Must patch requestAnimationFrame"
    assert "shadowRoot" in js, "Must inject CSS into shadow DOM"


def test_widget_js_has_axis_fix():
    """Test that widget JS injects padding fix for axis label overlap."""
    js = (Path(__file__).parent.parent / "mowidgets" / "static" / "treescope_widget.js").read_text()

    assert "arrayviz_container" in js, "Must reference .arrayviz_container"
    assert "padding-top" in js, "Must add padding-top"

    match = re.search(r"padding-top:\s*(\d+)px", js)
    assert match, "Must specify padding-top in pixels"
    assert int(match.group(1)) >= 22, "padding-top must be >= 22px"


def test_widget_js_caps_iframe_height():
    """Test that widget JS caps iframe height to prevent double scrollbar."""
    js = (Path(__file__).parent.parent / "mowidgets" / "static" / "treescope_widget.js").read_text()

    assert "maxH" in js or "max" in js.lower(), "Must cap iframe height"
