"""Formatting of custom attribute names."""

import pytest
from sphinx.testing.util import SphinxTestApp

from sphinx_doorstop.directives import (
    default_custom_attribute_formatter,
    format_custom_attribute_name,
)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("author", "Author"),
        ("verification_method", "Verification method"),
        ("invented-by", "Invented by"),
    ],
)
def test_default_formatter(name: str, expected: str) -> None:
    assert default_custom_attribute_formatter(name) == expected


def test_no_name_map_uses_default_formatter() -> None:
    assert format_custom_attribute_name("invented-by", None) == "Invented by"


def test_empty_name_map_keeps_names_as_is() -> None:
    assert format_custom_attribute_name("invented-by", {}) == "invented-by"


def test_name_map_entry_is_used() -> None:
    assert format_custom_attribute_name("invented-by", {"invented-by": "Author"}) == "Author"


def test_missing_name_map_entry_falls_back_to_default_formatter() -> None:
    assert format_custom_attribute_name("invented-by", {"other": "Other"}) == "Invented by"


@pytest.mark.sphinx("html", testroot="attribute-names", freshenv=True)
def test_missing_name_map_entry_warns_once(app: SphinxTestApp, warning) -> None:
    """Three items have the attribute without an entry in the name map, but it is reported once."""
    app.build()
    html = (app.outdir / "index.html").read_text(encoding="utf-8")

    assert warning.getvalue().count("has no entry for verification_method") == 1
    assert "has no entry for owner" not in warning.getvalue()
    assert html.count("Verification method") == 3
    assert html.count("Owner") == 3
