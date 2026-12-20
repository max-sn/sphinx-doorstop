"""Incremental builds read a page again when a Doorstop document it includes changes, and only then.

The page ``index`` includes the document ``REQ``, the page ``other`` the document ``TST``.
"""

import io
import re
from pathlib import Path

import pytest
from sphinx.application import Sphinx
from sphinx.util.docutils import docutils_namespace

ITEM = (
    "---\nactive: true\nderived: false\nlevel: {level}\nlinks: []\nnormative: true\nref: ''\nreviewed: null\n---\n\n"
)
# 1x1 PNG images with different pixels
PNG_A = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360f8cfc0f01f0005000201ce5f2bd40000000049454e44ae426082"
)
PNG_B = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c63f8cfc0c0f01f000501020171f3a1f50000000049454e44ae426082"
)


def write_item(doc_dir: Path, uid: str, level: int, title: str, text: str = "Text.") -> None:
    """Write a Markdown item file to ``doc_dir``."""
    (doc_dir / f"{uid}.md").write_text(ITEM.format(level=level) + f"# {title}\n\n{text}\n")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Sphinx project with the Doorstop tree next to the source directory."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text("extensions = ['sphinx_doorstop']\ndoorstop_root = '../design'\n")
    (src / "index.rst").write_text("Index\n=====\n\n.. toctree::\n\n   other\n\n.. doorstop:document:: REQ\n")
    (src / "other.rst").write_text("Other\n=====\n\n.. doorstop:document:: TST\n")
    # TST is a child of REQ, as a Doorstop tree has one root document
    for prefix, settings in (("REQ", "sep: ''"), ("TST", "sep: '-'\n  parent: REQ")):
        doc_dir = tmp_path / "design" / prefix.lower()
        (doc_dir / "assets").mkdir(parents=True)
        (doc_dir / ".doorstop.yml").write_text(
            f"settings:\n  digits: 3\n  itemformat: markdown\n  prefix: {prefix}\n  {settings}\n"
        )
    write_item(tmp_path / "design" / "req", "REQ001", 1, "First requirement", "![diagram](./assets/diagram.png)")
    (tmp_path / "design" / "req" / "assets" / "diagram.png").write_bytes(PNG_A)
    write_item(tmp_path / "design" / "tst", "TST-001", 1, "First test")
    build(tmp_path)
    return tmp_path


def build(project: Path) -> list[str]:
    """Build the project incrementally and return the names of the pages that were read."""
    status, warning = io.StringIO(), io.StringIO()
    src = project / "src"
    # Like sphinx-build, so the registrations of the previous build do not give warnings
    with docutils_namespace():
        app = Sphinx(src, src, project / "out", project / "doctrees", "html", status=status, warning=warning)
        app.build()
    assert warning.getvalue() == ""
    return re.findall(r"reading sources\.\.\. \[[^\]]*\] (\S+)", re.sub(r"\x1b\[[0-9;]*m", "", status.getvalue()))


def page(project: Path, name: str) -> str:
    return (project / "out" / f"{name}.html").read_text(encoding="utf-8")


def test_build_without_changes_reads_no_pages(project: Path) -> None:
    assert build(project) == []


def test_new_item_file_reads_page_again(project: Path) -> None:
    write_item(project / "design" / "req", "REQ002", 2, "Second requirement")

    assert build(project) == ["index"]
    assert "Second requirement" in page(project, "index")


def test_new_item_file_in_other_document_does_not_read_page_again(project: Path) -> None:
    write_item(project / "design" / "tst", "TST-002", 2, "Second test")

    assert build(project) == ["other"]
    assert "Second test" in page(project, "other")


def test_removed_item_file_reads_page_again(project: Path) -> None:
    write_item(project / "design" / "req", "REQ002", 2, "Second requirement")
    build(project)
    (project / "design" / "req" / "REQ002.md").unlink()

    assert build(project) == ["index"]
    assert "Second requirement" not in page(project, "index")


def test_changed_image_asset_is_copied_again(project: Path) -> None:
    (project / "design" / "req" / "assets" / "diagram.png").write_bytes(PNG_B)

    assert build(project) == ["index"]
    assert (project / "out" / "_images" / "diagram.png").read_bytes() == PNG_B
