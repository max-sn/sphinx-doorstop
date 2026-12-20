"""Finding Sphinx pages that must be read again because files were added to a Doorstop document."""

from collections.abc import Set as AbstractSet
from typing import TYPE_CHECKING, cast

import doorstop
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment

from sphinx_doorstop.utils import get_item_files

if TYPE_CHECKING:
    from sphinx_doorstop.domain import SphinxDoorstopDomain


def find_pages_with_new_item_files(
    app: Sphinx,
    env: BuildEnvironment,
    added: AbstractSet[str],
    changed: AbstractSet[str],
    removed: AbstractSet[str],
) -> list[str]:
    """Return the pages that include a Doorstop document of which the item files changed since they were read.

    Sphinx already reads a page again when the document config or one of its item files changes or is removed,
    because those are dependencies of the page. A new item file is not, so it is found here.

    Parameters
    ----------
    app
        The Sphinx application.
    env
        Sphinx build environment, with the data of the previous build.
    added
        Pages that are new since the previous build.
    changed
        Pages that Sphinx already reads again.
    removed
        Pages that were removed since the previous build.

    Returns
    -------
    docnames
        Names of the pages to read again.
    """
    domain = cast("SphinxDoorstopDomain", env.get_domain("doorstop"))
    documents = [doc for doc in domain.get_documents() if doc.sphinx_doc_name not in removed]
    if not documents:
        return []

    try:
        tree = doorstop.build(root=app.config["doorstop_root"])
    except doorstop.DoorstopError:
        # Reading the pages again reports the error
        return sorted({doc.sphinx_doc_name for doc in documents})

    outdated = set()
    for doc in documents:
        try:
            item_files = get_item_files(tree.find_document(doc.prefix))
        except doorstop.DoorstopError:
            item_files = None
        if item_files != doc.item_files:
            outdated.add(doc.sphinx_doc_name)
    return sorted(outdated)
