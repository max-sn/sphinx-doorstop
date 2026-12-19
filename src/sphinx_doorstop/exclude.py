"""Exclude Doorstop item files from the source files that Sphinx reads as pages."""

import re
from pathlib import Path

import doorstop
from doorstop.core.item import Item
from sphinx.application import Sphinx
from sphinx.config import Config


def item_file_patterns(doc: doorstop.Document, srcdir: Path) -> list[str]:
    """Return the Sphinx exclude patterns that match the Markdown item files of a Doorstop document.

    The patterns match the document prefix followed by a digit or separator, so other pages in the document
    directory (e.g. ``index.md``) do not match. They do not depend on the items that exist, because Sphinx reads all
    pages again when its exclude patterns change.

    Parameters
    ----------
    doc
        The Doorstop document.
    srcdir
        Resolved Sphinx source directory.

    Returns
    -------
    patterns
        Patterns relative to ``srcdir``. Empty if the document is outside ``srcdir`` or does not use Markdown items.
    """
    doc_dir = Path(doc.config).parent.resolve()
    if doc.itemformat != "markdown" or not doc_dir.is_relative_to(srcdir):
        return []

    relative_dir = doc_dir.relative_to(srcdir).as_posix()
    base = "" if relative_dir == "." else f"{escape_pattern(relative_dir)}/"
    # Doorstop also finds items in sub directories of the document
    return [
        f"{base}{sub_dirs}{escape_pattern(str(doc.prefix))}[-_.0-9]*{extension}"
        for sub_dirs in ("", "**/")
        for extension in Item.EXTENSIONS["markdown"]
    ]


def escape_pattern(text: str) -> str:
    """Escape the characters in ``text`` that have a special meaning in Sphinx exclude patterns."""
    return re.sub(r"([*?[])", r"[\1]", text)


def exclude_item_files(app: Sphinx, config: Config) -> None:
    """Add the Doorstop item files in the source directory to ``exclude_patterns``.

    Without this, Sphinx also reads the item files as separate pages if a Markdown parser is enabled.

    Parameters
    ----------
    app
        The Sphinx application.
    config
        Sphinx configuration, of which ``exclude_patterns`` is extended.
    """
    srcdir = Path(app.srcdir).resolve()
    try:
        tree = doorstop.build(root=(srcdir / config["doorstop_root"]).resolve())
    except doorstop.DoorstopError:
        # The doorstop:document directive reports this error, if it is used
        return

    patterns = sorted(pattern for doc in tree for pattern in item_file_patterns(doc, srcdir))
    config["exclude_patterns"] = [*config["exclude_patterns"], *patterns]
