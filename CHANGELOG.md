# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-20

### Added

- The `doorstop:ref` role resolves references to Doorstop items and documents, and warns for unknown ones.
- Markdown links to other items become cross-references when `myst_parser` is enabled, also for items in another
  document directory.
- Support for parallel builds.
- Documentation of references to items and documents.

### Changed

- Headings in item text get HTML IDs prefixed with the item anchor, e.g. `doorstop-item-REQ002-rationale` instead of
  `rationale`. Links within the item are updated, but links to the old IDs from elsewhere break.
- Items without a Markdown header get a title: heading items the first line of their text, which is then left out of
  the text below the title, and other items their UID.
- `doorstop_root` is resolved against the directory of `conf.py` instead of the source directory. This only makes a
  difference when building with `sphinx-build -c`.
- Errors in `{eval-rst}` blocks in item text are reported as Sphinx warnings, so builds with `-W` fail on them.
- The warning for a custom attribute missing from `doorstop_custom_attribute_name_map` is given once per attribute
  name instead of for every item.

### Fixed

- Item files in the Sphinx source directory were read as separate pages when `myst_parser` is enabled.
- Duplicate HTML IDs for items, document sections and repeated headings in item text.
- MyST warned `myst.header` for every item with sub headings.
- Items without a Markdown header got an empty title, and the build crashed when Doorstop headers are disabled.
- Warnings about item text were reported at `<doorstop-item>` or the page, instead of the item file and line.
- Incremental builds did not pick up new or removed item files.
- Items with skipped levels are nested in the closest preceding item, and documents starting below level 1 no longer
  crash the build.
- Item images were broken on pages in a sub directory.
- Parallel builds crashed, because the domain data could not be merged.

## [0.0.2] - 2026-11-27

### Added

- Support for Doorstop item image assets.

## [0.0.1] - 2026-11-26

### Added

- Initial version
- Include Doorstop items
  - With review status and published attributes as field list
- Reference Doorstop items with `` :any:`<uid>` `` (or Markdown syntax `[<uid>](<uid>.md)` inside the items
  themselves).

[Unreleased]: https://github.com/max-sn/sphinx-doorstop/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/max-sn/sphinx-doorstop/compare/v0.0.2...v0.1.0
[0.0.2]: https://github.com/max-sn/sphinx-doorstop/compare/v0.0.1...v0.0.2
[0.0.1]: https://github.com/max-sn/sphinx-doorstop/releases/tag/v0.0.1
