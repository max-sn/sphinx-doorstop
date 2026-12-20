"""``doorstop_root`` is relative to the directory of ``conf.py``, also when that is not the source directory."""

import io
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.environment import CONFIG_OK

ITEM = "---\nactive: true\nderived: false\nlevel: 1\nlinks: []\nnormative: true\nref: ''\nreviewed: null\n---\n\n"
DOORSTOP_YML = "settings:\n  digits: 3\n  itemformat: markdown\n  prefix: REQ\n  sep: ''\n"


def write_tree(design: Path) -> None:
    """Write a Doorstop tree with one document ``REQ`` and one item ``REQ001`` to ``design``."""
    (design / "req").mkdir(parents=True)
    (design / "req" / ".doorstop.yml").write_text(DOORSTOP_YML)
    (design / "req" / "REQ001.md").write_text(ITEM + "# Title\n\nThe requirement text.\n")


def build(tmp_path: Path, doorstop_root: str, extensions: list[str]) -> tuple[Sphinx, str]:
    """Build ``tmp_path/src`` with ``conf.py`` in ``tmp_path/config/conf``; return the app and the warnings."""
    srcdir, confdir = tmp_path / "src", tmp_path / "config" / "conf"
    srcdir.mkdir(exist_ok=True)
    confdir.mkdir(parents=True, exist_ok=True)
    (srcdir / "index.rst").write_text("Requirements\n============\n\n.. doorstop:document:: REQ\n")
    (confdir / "conf.py").write_text(f"extensions = {extensions!r}\ndoorstop_root = {doorstop_root!r}\n")
    warning = io.StringIO()
    app = Sphinx(srcdir, confdir, tmp_path / "out", tmp_path / "doctrees", "html", status=None, warning=warning)
    app.build()
    return app, warning.getvalue()


def test_doorstop_root_is_relative_to_conf_dir(tmp_path: Path) -> None:
    write_tree(tmp_path / "config" / "conf" / "design")

    app, warnings = build(tmp_path, "design", ["sphinx_doorstop"])

    assert warnings == ""
    assert app.config["doorstop_root"] == str((tmp_path / "config" / "conf" / "design").resolve())
    assert "The requirement text." in (tmp_path / "out" / "index.html").read_text(encoding="utf-8")


def test_item_files_in_source_dir_are_excluded_with_separate_conf_dir(tmp_path: Path) -> None:
    write_tree(tmp_path / "src" / "design")

    app, warnings = build(tmp_path, "../../src/design", ["sphinx_doorstop", "myst_parser"])

    assert "toc.not_included" not in warnings
    assert app.env.found_docs == {"index"}


def test_second_build_reads_nothing_again(tmp_path: Path) -> None:
    """The resolved ``doorstop_root`` is the same in each build, so it does not make Sphinx read all pages again."""
    write_tree(tmp_path / "config" / "conf" / "design")
    build(tmp_path, "design", ["sphinx_doorstop"])

    app, _ = build(tmp_path, "design", ["sphinx_doorstop"])

    assert app.env.config_status == CONFIG_OK
    assert list(app.builder.get_outdated_docs()) == []
