# My Library Addon

## Purpose

This is a small example Odoo 18 application for storing and listing library books. It currently has no borrowing workflow, borrower relationship, or custom controller.

## Folder map

- `__manifest__.py` depends on `base` and `web`, and loads the access CSV before the library view/action XML.
- `__init__.py` imports `models`; `models/__init__.py` imports `library_book.py`.
- `models/`: the `library.book` model and its fields.
- `security/`: model access rights.
- `views/`: the Books action and Library/Books menus.

The current model stores title, author, and an available/borrowed selection. The interface relies on Odoo's default views; the XML does not define custom list or form layouts. Keep this learning/example module separate from lecturer-training business logic.
