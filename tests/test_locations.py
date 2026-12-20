"""Locations of warnings about item text.

Warnings about item text name the item file, with the line number in that file. This holds for warnings found
while parsing (by MyST and docutils) and for warnings found while resolving references.
"""

import re

import pytest
from sphinx.testing.util import SphinxTestApp

pytestmark = pytest.mark.sphinx("html", testroot="locations", freshenv=True)

PARSERS = [
    pytest.param("docutils", id="without-myst-extension"),
    pytest.param(
        "sphinx",
        id="with-myst-extension",
        marks=pytest.mark.sphinx(confoverrides={"extensions": ["sphinx_doorstop", "myst_parser"]}),
    ),
]

# Item, line in the item file, and part of the warning
WARNINGS = [
    pytest.param("REQ001", 15, "Unknown directive type: 'nosuchdirective'", id="myst-with-header"),
    pytest.param("REQ001", 18, "NOPE001 not found", id="reference"),
    pytest.param("REQ002", 13, "Unknown directive type: 'nosuchdirective'", id="myst-heading-item"),
    pytest.param("REQ002", 17, 'Unknown interpreted text role "nosuchrole"', id="docutils"),
    pytest.param("REQ003", 17, "Unknown directive type: 'nosuchdirective'", id="myst-blank-lines"),
    pytest.param("REQ003", 20, "NOPE003 not found", id="reference-other-item"),
]


def warning_lines(warning) -> list[str]:
    """Return the warnings without colour codes, with forward slashes in paths."""
    return [re.sub(r"\x1b\[[0-9;]*m", "", line).replace("\\", "/") for line in warning.getvalue().splitlines()]


@pytest.mark.parametrize(("uid", "line", "message"), WARNINGS)
@pytest.mark.parametrize("parser", PARSERS)
def test_warning_names_item_file_and_line(app: SphinxTestApp, warning, parser: str, uid: str, line: int, message):
    app.build()
    location = f"design/req/{uid}.md:{line}:"
    assert [w for w in warning_lines(warning) if message in w and location in w], warning.getvalue()


@pytest.mark.parametrize("parser", PARSERS)
def test_no_warning_names_placeholder_or_page(app: SphinxTestApp, warning, parser: str) -> None:
    app.build()
    lines = warning_lines(warning)
    assert [w for w in lines if "<doorstop-item>" in w or "index.rst" in w] == []
