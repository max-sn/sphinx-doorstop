"""Helper functions for Doorstop names and attributes."""

import re
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import doorstop

# Line that starts or ends the YAML front matter of a Markdown item file, as in python-frontmatter
FRONT_MATTER_BOUNDARY = re.compile(r"^-{3,}\s*$")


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
    return Path(path).name.removesuffix(".md").removesuffix(".MD")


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


def get_item_files(doc: "doorstop.Document") -> frozenset[str]:
    """Return the absolute paths of the item files of a Doorstop document, including inactive items.

    Parameters
    ----------
    doc
        The Doorstop document.

    Returns
    -------
    item_files
        Absolute paths of the item files.
    """
    # _iter() also yields inactive items, unlike iterating the document
    return frozenset(str(Path(item.path).resolve()) for item in doc._iter() if item.path)


def get_item_text_line(item: "doorstop.Item", text: str) -> int | None:
    """Return the line in the item file where ``text`` starts.

    Doorstop keeps the lines of the item text as they are in the file, apart from trailing whitespace, so the text
    can be found in the file after the YAML front matter.

    Parameters
    ----------
    item
        The Doorstop item.
    text
        The item text, or the part of it shown below the item title.

    Returns
    -------
    line
        The line number (starting at 1) in the item file where ``text`` starts, or ``None`` if the text is empty or
        cannot be found in the file.
    """
    text_lines = text.split("\n")
    if not text.strip() or not item.path:
        return None
    try:
        file_lines = [line.rstrip() for line in Path(item.path).read_text(encoding="utf-8").splitlines()]
    except OSError:
        return None
    start = 0
    if file_lines and FRONT_MATTER_BOUNDARY.match(file_lines[0]):
        start = next((i + 1 for i in range(1, len(file_lines)) if FRONT_MATTER_BOUNDARY.match(file_lines[i])), 0)
    for index in range(start, len(file_lines) - len(text_lines) + 1):
        if file_lines[index : index + len(text_lines)] == text_lines:
            return index + 1
    return None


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
