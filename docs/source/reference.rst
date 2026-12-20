Reference
=========

Configuration
-------------

.. confval:: doorstop_root
    :type: ``str | Path``

    The root directory of the Doorstop tree. A relative path is relative to the
    directory of Sphinx's ``conf.py`` file, also when that is not the source
    directory (``sphinx-build -c``). Default ``"."``.

    If the Doorstop tree is inside the Sphinx source directory, its Markdown item
    files are added to Sphinx's `exclude_patterns`_ automatically, so they are not
    read as separate pages. Other files in the document directories, e.g. an
    ``index.md``, can still be used as pages.

.. confval:: doorstop_custom_attribute_name_map
    :type: ``dict[str, str] | None``

    A dictionary that maps custom attribute names to publish names. For example::

        doorstop_custom_attribute_name_map = {"invented-by": "Author"}

    If an attribute name is not present in the dictionary this is logged as a warning, once per attribute name.

    If omitted or set to ``None``, a default formatter will be used that replaces separators with spaces and capitalizes
    the name. The used function is shown below.

    .. literalinclude:: ../../src/sphinx_doorstop/directives.py
        :pyobject: default_custom_attribute_formatter

    If it is set to ``{}``, the default formatter is not used, and missing attribute names are not logged as warning.

Directives
----------

.. rst:directive:: .. doorstop:document:: <prefix>

    Include all items from a document with ``<prefix>``.

    Each item gets a heading with the Markdown header of the item (its first
    line, if that starts with ``#``). Without a header, the heading is the
    same as in ``doorstop publish``: a heading item (a level that ends in
    ``.0``, and not normative) uses the first line of its text, and other
    items use their UID. For a heading item, that first line is not repeated
    below the heading.

    .. rst:directive:option:: numbered

        Add the `Doorstop item level`_ as heading number for every item in this
        document.

Roles
-----

.. rst:role:: doorstop:ref

    Reference a Doorstop item by its UID, or a Doorstop document by its prefix.
    The item or document must be included in the Sphinx project with
    :rst:dir:`doorstop:document`. For example:

    .. code-block:: rst

        See :doorstop:ref:`REQ001`, or all requirements in :doorstop:ref:`REQ`.

    The link text is the UID or prefix. To use another text, add the target in
    angle brackets:

    .. code-block:: rst

        See :doorstop:ref:`the first requirement <REQ001>`.

    Sphinx logs a warning if the item or document is not found.

    Sphinx's `any role`_ finds Doorstop items and documents as well.

Links between items
-------------------

In the text of an item, use a normal Markdown link to the file of another item.
These links also work in editors and on sites such as GitHub:

.. code-block:: markdown

    See [REQ002](REQ002.md), or [the test](../tests/TST001.md) in another document.

The link becomes a reference to the item in the Sphinx build, also if that item
is included on another page. As with :rst:role:`doorstop:ref`, the linked item
must be included in the Sphinx project.

.. _exclude_patterns: https://www.sphinx-doc.org/en/master/usage/configuration.html#confval-exclude_patterns
.. _any role: https://www.sphinx-doc.org/en/master/usage/referencing.html#role-any
.. _Doorstop item level: https://doorstop.readthedocs.io/en/latest/reference/item.html#level
