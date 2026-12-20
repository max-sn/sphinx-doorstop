"""Titles of items without a Markdown header, mirroring ``doorstop publish``.

* Heading items (level ``x.0``) use the first line of their text, which is then left out of the item text.
* Other items use their UID.
"""

import pytest
from docutils import nodes
from helpers import find_section, item_anchor, section_title
from sphinx.testing.util import SphinxTestApp

pytestmark = pytest.mark.sphinx("html", testroot="headers", freshenv=True)


@pytest.fixture
def doctree(app: SphinxTestApp) -> nodes.document:
    app.build()
    return app.env.get_doctree("index")


def test_heading_item_without_header_uses_first_line(doctree) -> None:
    assert section_title(find_section(doctree, item_anchor("REQ001"))) == "Scope"


def test_normative_item_without_header_uses_uid(doctree) -> None:
    assert section_title(find_section(doctree, item_anchor("REQ002"))) == "REQ002"


def test_heading_item_without_header_leaves_first_line_out_of_text(doctree) -> None:
    paragraphs = [
        paragraph.astext() for paragraph in find_section(doctree, item_anchor("REQ001")).findall(nodes.paragraph)
    ]
    assert "A heading item without a Markdown header." in paragraphs
    assert "Scope" not in paragraphs


def test_normative_item_without_header_keeps_its_text(doctree) -> None:
    paragraphs = [
        paragraph.astext() for paragraph in find_section(doctree, item_anchor("REQ002")).findall(nodes.paragraph)
    ]
    assert "The system shall work without a Markdown header." in paragraphs
