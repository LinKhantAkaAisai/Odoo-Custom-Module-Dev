# Library Views

## Purpose

This folder contains the Odoo user interface for the library-book model.

`library_book_views.xml` creates an `ir.actions.act_window` for `library.book` with list and form modes, then adds a Library root menu and a Books child menu bound to that action. It does not declare custom `<record model="ir.ui.view">` list/form layouts, so Odoo supplies the default views for the model's fields.

Keep the action's `res_model` aligned with `models/library_book.py` and ensure the XML file remains in the manifest's `data` list.
