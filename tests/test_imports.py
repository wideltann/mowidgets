"""Test that all widgets can be imported."""


def test_import_package():
    import mowidgets


def test_import_treescope_widget():
    from mowidgets import TreescopeWidget


def test_import_treescope_show():
    from mowidgets import treescope_show


def test_import_from_widget_module():
    from mowidgets.widget import TreescopeWidget, treescope_show


def test_no_unexpected_dependencies():
    """Guard against accidentally adding dependencies to pyproject.toml."""
    import tomllib
    from pathlib import Path

    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    data = tomllib.loads(pyproject.read_text())
    deps = {
        d.split(">")[0].split("<")[0].split("=")[0].split("[")[0].strip()
        for d in data["project"]["dependencies"]
    }
    allowed = {"anywidget", "treescope", "traitlets"}
    assert deps == allowed, f"Unexpected dependencies: {deps - allowed}"
