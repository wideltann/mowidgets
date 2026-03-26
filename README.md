# mowidgets

Collection of anywidgets for marimo notebooks.

## Install

```bash
pip install mowidgets
```

Or install directly from GitHub:

```bash
pip install git+https://github.com/wideltann/mowidgets.git
```

## Widgets

### TreescopeWidget

Interactive [treescope](https://github.com/google-deepmind/treescope) viewer for exploring nested Python objects and numpy arrays with colorful heatmap visualizations.

```python
import marimo as mo
from mowidgets import treescope_show

widget = mo.ui.anywidget(treescope_show(my_object))
widget
```
