"""Handling of the extension's configuration values."""

from pathlib import Path

from sphinx.application import Sphinx
from sphinx.config import Config


def resolve_doorstop_root(app: Sphinx, config: Config) -> None:
    """Make ``doorstop_root`` an absolute path, resolved against the directory of ``conf.py``.

    Sphinx runs ``conf.py`` in its own directory, which differs from the source directory when building with
    ``sphinx-build -c``. Resolving the path once here means the rest of the extension does not need the conf
    directory.

    Parameters
    ----------
    app
        The Sphinx application.
    config
        Sphinx configuration, of which ``doorstop_root`` is updated.
    """
    # A string, like the default value: Sphinx warns about a value with another type than the default
    config["doorstop_root"] = str((Path(app.confdir) / config["doorstop_root"]).resolve())
