# Library Models

## Purpose

This folder defines the library addon’s Odoo data model.

`library_book.py` declares the `library.book` model:

- `name` is the required book title.
- `author` is an optional character field.
- `state` is a required selection with `available` as its default and `borrowed` as its other value.

There are currently no methods for lending, returning, or assigning a book to a borrower; the state is only stored as a field. Add such workflow behavior here if required, and keep the access CSV and UI consistent with it. `models/__init__.py` imports this file for Odoo registration.
