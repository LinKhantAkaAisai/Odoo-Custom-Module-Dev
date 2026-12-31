from werkzeug.exceptions import Forbidden

from odoo import models

PROTECTED = ("training_video", "binary_content")


class IrBinary(models.AbstractModel):
    _inherit = "ir.binary"

    def _get_stream_from(self, record, field_name="raw", *args, **kwargs):
        # /web/content serves files directly, so the lock is checked here too
        slide, field = None, field_name
        if record._name == "slide.slide":
            slide = record
        elif record._name == "ir.attachment" and record.sudo().res_model == "slide.slide":
            slide = self.env["slide.slide"].browse(record.sudo().res_id)
            field = record.sudo().res_field
        if slide and field in PROTECTED and not self.env.su:
            channel = slide.channel_id
            if field == "training_video" and not (channel.is_member or channel.can_publish):
                raise Forbidden()
            if slide._is_locked():
                raise Forbidden("Finish the earlier videos first.")
        return super()._get_stream_from(record, field_name, *args, **kwargs)
