"""Treescope anywidget for marimo notebooks."""

from pathlib import Path

import anywidget
import treescope
import traitlets

_STATIC = Path(__file__).parent / "static"


class TreescopeWidget(anywidget.AnyWidget):
    """Render any Python object with treescope's interactive HTML viewer.

    The widget embeds treescope's output in an iframe with patched browser
    APIs (IntersectionObserver, requestAnimationFrame) so that treescope's
    lazy-loading and deferred rendering work inside marimo's shadow DOM.

    Example::

        import marimo as mo
        from marimo_treescope import TreescopeWidget, treescope_show

        widget = mo.ui.anywidget(treescope_show(my_object))
        widget
    """

    _esm = _STATIC / "treescope_widget.js"
    _css = _STATIC / "treescope_widget.css"
    html_content = traitlets.Unicode("").tag(sync=True)


def treescope_show(obj, autovisualize=True, **kwargs):
    """Render a Python object with treescope and return a widget.

    Args:
        obj: Any Python object to render.
        autovisualize: If True, enable treescope's ArrayAutovisualizer
            for colorful array heatmaps. Defaults to True.
        **kwargs: Extra keyword arguments forwarded to
            ``treescope.render_to_html``.

    Returns:
        A ``TreescopeWidget`` whose ``html_content`` trait holds the
        rendered HTML.
    """
    kwargs.setdefault("compressed", False)
    if autovisualize:
        with treescope.active_autovisualizer.set_scoped(
            treescope.ArrayAutovisualizer()
        ):
            html = treescope.render_to_html(obj, **kwargs)
    else:
        html = treescope.render_to_html(obj, **kwargs)
    return TreescopeWidget(html_content=html)
