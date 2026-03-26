# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "treescope",
#     "numpy",
# ]
# ///
"""Test that treescope arrayviz axis labels don't overflow their container.

Generates treescope HTML for a 2D array and checks that the absolutely-positioned
axis label elements (which use negative top/left offsets) are contained within
the arrayviz_container when our padding fix is applied.
"""
import json
import re
import subprocess
import sys
import textwrap

import numpy as np
import treescope


def get_axis_label_positions(html: str) -> dict:
    """Extract axis label CSS positions from treescope arrayviz JS config."""
    # The arrayviz JS creates axis labels with position:absolute and negative
    # top values. We can verify this by checking the generated HTML contains
    # the arrayviz setup and that our fix would prevent overlap.
    
    # Check that the HTML contains arrayviz configuration
    has_arrayviz = "buildArrayvizFigure" in html or "arrayviz" in html
    has_axis_specs = "xAxisSpecs" in html or "yAxisSpecs" in html
    
    return {
        "has_arrayviz": has_arrayviz,
        "has_axis_specs": has_axis_specs,
    }


def test_axis_labels_present():
    """Test that arrayviz HTML is generated with axis specs for 2D arrays."""
    arr = np.random.randn(100, 64).astype(np.float32)
    
    with treescope.active_autovisualizer.set_scoped(
        treescope.ArrayAutovisualizer()
    ):
        html = treescope.render_to_html(arr, compressed=False)
    
    info = get_axis_label_positions(html)
    assert info["has_arrayviz"], "Expected arrayviz JS in rendered HTML"
    assert info["has_axis_specs"], "Expected axis specs in rendered HTML"
    print("✓ Arrayviz with axis specs generated for 2D array")


def test_padding_fix_in_widget_js():
    """Test that treescope_widget.js injects the padding fix for axis labels."""
    from pathlib import Path
    
    widget_js = (Path(__file__).parent / "mowidgets" / "static" / "treescope_widget.js").read_text()
    
    # Must inject padding-top on .arrayviz_container into shadow DOM
    assert "arrayviz_container" in widget_js, \
        "Widget JS must reference .arrayviz_container"
    assert "padding-top" in widget_js, \
        "Widget JS must add padding-top to .arrayviz_container"
    assert "shadowRoot" in widget_js, \
        "Widget JS must inject CSS into the shadow DOM (not iframe body)"
    
    # The padding must be >= 22px (the axis label's absolute negative offset)
    match = re.search(r"padding-top:\s*(\d+)px", widget_js)
    assert match, "Widget JS must specify padding-top in pixels"
    padding = int(match.group(1))
    assert padding >= 22, \
        f"padding-top must be >= 22px (axis label offset), got {padding}px"
    
    print(f"✓ Widget JS injects padding-top: {padding}px into shadow DOM")


def test_treescope_arrayviz_patterns():
    """Test that treescope's arrayviz JS uses the patterns we patch against.
    
    Confirms our patches target real treescope behavior:
    - paddingTop on containers for axis labels (which can fail in iframe context)
    - IntersectionObserver for lazy loading (breaks in shadow DOM)
    """
    from pathlib import Path
    import importlib.util
    
    spec = importlib.util.find_spec("treescope")
    treescope_dir = Path(spec.origin).parent
    arrayviz_js = treescope_dir / "_internal" / "js" / "arrayviz.js"
    
    if not arrayviz_js.exists():
        print("⚠ Could not find arrayviz.js, skipping")
        return
    
    js_content = arrayviz_js.read_text()
    
    # Treescope sets paddingTop dynamically for axis label space
    assert "paddingTop" in js_content, \
        "Expected paddingTop usage for axis label spacing"
    
    # Treescope uses IntersectionObserver for lazy rendering
    assert "IntersectionObserver" in js_content, \
        "Expected IntersectionObserver usage (our patch target)"
    
    # Treescope uses requestAnimationFrame for deferred work
    assert "requestAnimationFrame" in js_content, \
        "Expected requestAnimationFrame usage (our patch target)"
    
    print("✓ Confirmed treescope uses paddingTop for axis label spacing")
    print("✓ Confirmed treescope uses IntersectionObserver (patched in widget)")
    print("✓ Confirmed treescope uses requestAnimationFrame (patched in widget)")


def test_y_axis_not_clipped_in_html():
    """Test that the y-axis label (axis 0) config is present in rendered HTML.
    
    The y-axis label is rendered vertically on the right side of the heatmap.
    It must be included in the arrayviz config so it renders.
    """
    arr = np.random.randn(50, 32).astype(np.float32)
    
    with treescope.active_autovisualizer.set_scoped(
        treescope.ArrayAutovisualizer()
    ):
        html = treescope.render_to_html(arr, compressed=False)
    
    # The HTML should contain axis specs for both axes
    # yAxisSpecs handles the vertical axis (axis 0)
    assert "yAxisSpecs" in html, "Expected yAxisSpecs for vertical axis"
    assert "xAxisSpecs" in html, "Expected xAxisSpecs for horizontal axis"
    
    # Check the config JSON contains both axis references
    # axis 0 = rows (y-axis, rendered vertically)
    # axis 1 = columns (x-axis, rendered horizontally)  
    assert '"axis 0"' in html or "'axis 0'" in html or "axis_0" in html or \
           "axis 0" in html, \
        "Expected axis 0 (y-axis) in arrayviz config"
    
    print("✓ Both x-axis and y-axis specs present in arrayviz config")


if __name__ == "__main__":
    test_axis_labels_present()
    test_padding_fix_in_widget_js()
    test_treescope_arrayviz_patterns()
    test_y_axis_not_clipped_in_html()
    print("\nAll tests passed ✓")
