# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo",
#     "anywidget",
#     "traitlets",
#     "treescope",
#     "numpy",
# ]
# ///

import marimo

__generated_with = "0.21.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import anywidget
    import traitlets
    import treescope
    from pathlib import Path

    return Path, anywidget, mo, traitlets, treescope


@app.cell
def _(Path, anywidget, traitlets, treescope):
    _here = Path(__file__).parent

    class TreescopeWidget(anywidget.AnyWidget):
        _esm = _here / "mowidgets" / "static" / "treescope_widget.js"
        _css = _here / "mowidgets" / "static" / "treescope_widget.css"
        html_content = traitlets.Unicode("").tag(sync=True)

    def treescope_show(obj, autovisualize=True, **kwargs):
        """Render any Python object with treescope and return a widget."""
        kwargs.setdefault("compressed", False)
        if autovisualize:
            with treescope.active_autovisualizer.set_scoped(
                treescope.ArrayAutovisualizer()
            ):
                html = treescope.render_to_html(obj, **kwargs)
        else:
            html = treescope.render_to_html(obj, **kwargs)
        return TreescopeWidget(html_content=html)

    return (treescope_show,)


@app.cell
def _(mo, treescope_show):
    import numpy as np

    np.random.seed(42)

    embed_dim = 256
    num_heads = 8
    head_dim = embed_dim // num_heads
    vocab_size = 32000
    ff_dim = 1024

    def make_attention_block(name):
        return {
            "pre_attention_norm": {
                "scale.weights": np.ones(embed_dim, dtype=np.float32),
            },
            "attn": {
                "q_proj": np.random.randn(embed_dim, num_heads, head_dim).astype(np.float32) * 0.02,
                "k_proj": np.random.randn(embed_dim, num_heads, head_dim).astype(np.float32) * 0.02,
                "v_proj": np.random.randn(embed_dim, num_heads, head_dim).astype(np.float32) * 0.02,
                "o_proj": np.random.randn(num_heads, head_dim, embed_dim).astype(np.float32) * 0.02,
            },
            "pre_ff_norm": {
                "scale.weights": np.ones(embed_dim, dtype=np.float32),
            },
            "ff": {
                "gate_proj": np.random.randn(embed_dim, ff_dim).astype(np.float32) * 0.02,
                "up_proj": np.random.randn(embed_dim, ff_dim).astype(np.float32) * 0.02,
                "down_proj": np.random.randn(ff_dim, embed_dim).astype(np.float32) * 0.02,
            },
        }

    transformer = {
        "transformer": {
            "embedder.embeddings": np.random.randn(vocab_size, embed_dim).astype(np.float32) * 0.02,
            "block_0": make_attention_block("block_0"),
            "block_1": make_attention_block("block_1"),
            "block_2": make_attention_block("block_2"),
            "block_3": make_attention_block("block_3"),
            "final_norm": {
                "scale.weights": np.ones(embed_dim, dtype=np.float32),
            },
        }
    }

    widget = mo.ui.anywidget(treescope_show(transformer))
    widget
    return


if __name__ == "__main__":
    app.run()
