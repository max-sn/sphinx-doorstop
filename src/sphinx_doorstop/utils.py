"""Helper functions for Doorstop names and attributes."""

import posixpath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import doorstop


def doorstop_target_name(target: str) -> str:
    """Return the Doorstop UID or document prefix that ``target`` refers to.

    Parameters
    ----------
    target
        A plain UID or prefix, or a (relative) path to an item file as used in Markdown links between items, e.g.
        ``REQ002.md`` or ``../other/OTH001.md#anchor``.

    Returns
    -------
    name
        The UID or prefix, e.g. ``REQ002`` or ``OTH001``.
    """
    path = target.split("#", 1)[0]
    return posixpath.basename(path).removesuffix(".md").removesuffix(".MD")


def get_document_title(doc: "doorstop.Document") -> str:
    """Return the title of a Doorstop document.

    Parameters
    ----------
    doc
        The Doorstop document.

    Returns
    -------
    title
        The ``title`` from the ``doc`` attributes in the document's ``.doorstop.yml``, or the document prefix if
        it has none.
    """
    if doc._attribute_defaults:
        return doc._attribute_defaults.get("doc", {}).get("title", doc.prefix)
    return doc.prefix


def get_item_title_and_text(item: "doorstop.Item") -> tuple[str, str]:
    """Return the title of a Doorstop item, and the text to show below it.

    This mirrors ``doorstop publish`` for items without a Markdown header: heading items use the first line of
    their text, other items their UID.

    Parameters
    ----------
    item
        The Doorstop item.

    Returns
    -------
    title
        The item's Markdown header. Without a header, the first line of the text for a heading item, or the UID.
    text
        The item's text. For a heading item without a header, the first line is left out, as it is the title.
    """
    text = str(item.text)
    if item.header:
        return str(item.header), text
    if item.heading:
        first_line, _, rest = text.lstrip("\n").partition("\n")
        if first_line.strip():
            return first_line.strip(), rest
    return str(item.uid), text
