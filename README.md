# mowidgets

Collection of anywidgets for marimo notebooks.

## Widgets

### TreescopeWidget

Interactive [treescope](https://github.com/google-deepmind/treescope) viewer for exploring nested Python objects and numpy arrays with colorful heatmap visualizations.

```python
import marimo as mo
from mowidgets import treescope_show

widget = mo.ui.anywidget(treescope_show(my_object))
widget
```

## Install

```bash
pip install mowidgets
```
