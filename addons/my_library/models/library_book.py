from odoo import fields, models
 
 
class LibraryBook(models.Model):
    _name = "library.book"
    _description = "Library Book"
 
    name = fields.Char(string="Title", required=True)
    author = fields.Char()
    state = fields.Selection(
        [("available", "Available"), ("borrowed", "Borrowed")],
        default="available",
        required=True,
    )