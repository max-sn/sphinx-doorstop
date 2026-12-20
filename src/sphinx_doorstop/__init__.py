"""Sphinx extension to include Doorstop documents and items in a Sphinx build."""

from pathlib import Path

from sphinx.application import Sphinx
from sphinx.util.typing import ExtensionMetadata

from sphinx_doorstop._version import __version__
from sphinx_doorstop.config import resolve_doorstop_root
from sphinx_doorstop.domain import SphinxDoorstopDomain
from sphinx_doorstop.exclude import exclude_item_files
from sphinx_doorstop.outdated import find_pages_with_new_item_files


def setup(app: Sphinx) -> ExtensionMetadata:
    """Register the configuration values and the ``doorstop`` domain with Sphinx.

    Parameters
    ----------
    app
        The Sphinx application that loads the extension.

    Returns
    -------
    metadata
        Extension metadata: the version and whether parallel reading and writing are safe.
    """
    app.add_config_value(
        "doorstop_root",
        default=".",
        rebuild="env",
        types=[Path],
        description="Root directory of the doorstop tree, relative to the Sphinx conf dir.",
    )
    app.add_config_value(
        "doorstop_custom_attribute_name_map",
        default=None,
        rebuild="env",
        types=[dict],
        description=(
            "Dictionary to map custom attribute names to publish names. If omitted, names will be capitalized and "
            "separators such as '-' and '_' will be replaced by spaces. Set to ``{}`` to turn off the default "
            "formatter."
        ),
    )
    app.add_domain(SphinxDoorstopDomain)
    # Resolve doorstop_root before the item files are excluded, as that needs the Doorstop tree
    app.connect("config-inited", resolve_doorstop_root, priority=400)
    app.connect("config-inited", exclude_item_files)
    app.connect("env-get-outdated", find_pages_with_new_item_files)

    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
