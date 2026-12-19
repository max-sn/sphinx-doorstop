"""Excluding Doorstop item files inside the Sphinx source directory from the pages that Sphinx reads."""

import pytest
from helpers import doorstop_domain, item_anchor
from sphinx.testing.util import SphinxTestApp

from sphinx_doorstop.exclude import escape_pattern

pytestmark = pytest.mark.sphinx("html", testroot="item-files", freshenv=True)


def test_only_item_files_are_excluded(app: SphinxTestApp, warning) -> None:
    """Other pages in a document directory, and pages that only start with the prefix, are still read."""
    app.build()

    assert app.env.found_docs == {"index", "req/index", "req/REQUIREMENTS"}
    assert "isn't included in any toctree" not in warning.getvalue()


def test_excluded_items_are_still_included_by_the_directive(app: SphinxTestApp) -> None:
    app.build()

    assert {item.anchor for item in doorstop_domain(app).get_items()} == {
        item_anchor("REQ001"),
        item_anchor("REQ002"),
        item_anchor("TST-001"),
    }


def test_exclude_patterns_of_the_project_are_kept(app: SphinxTestApp) -> None:
    assert "ignored.md" in app.config.exclude_patterns


@pytest.mark.sphinx(testroot="basic", confoverrides={"doorstop_root": "does-not-exist"})
def test_missing_doorstop_root_adds_no_patterns(app: SphinxTestApp) -> None:
    assert app.config.exclude_patterns == []


def test_escape_pattern() -> None:
    assert escape_pattern("docs[1]/a*b?") == "docs[[]1]/a[*]b[?]"
