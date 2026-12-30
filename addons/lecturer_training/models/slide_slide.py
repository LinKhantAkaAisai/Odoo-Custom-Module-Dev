from markupsafe import Markup

from odoo import api, fields, models


class Slide(models.Model):
    _inherit = "slide.slide"

    training_video = fields.Binary(string="Training Video (MP4)", attachment=True)

    @api.depends("slide_category", "google_drive_id", "video_source_type",
                 "youtube_id", "training_video")
    def _compute_embed_code(self):
        super()._compute_embed_code()
        for slide in self:
            if slide.training_video:
                code = Markup(
                    '<iframe src="/training/embed/%s" class="o_wslides_iframe_viewer" '
                    'allowfullscreen="true" frameborder="0"></iframe>'
                ) % slide.id
                slide.embed_code = code
                slide.embed_code_external = code

    @api.depends("video_url", "training_video", "slide_category")
    def _compute_video_source_type(self):
        super()._compute_video_source_type()
        for slide in self:
            if slide.training_video and slide.slide_category == "video":
                # Reuse Odoo's iframe-based viewer for our local video
                slide.video_source_type = "google_drive"

    @api.depends("training_video")
    def _compute_mark_complete_actions(self):
        super()._compute_mark_complete_actions()
        for slide in self:
            if slide.training_video:
                # Opening the lesson or clicking a button must not complete it
                slide.can_self_mark_completed = False

    def write(self, vals):
        result = super().write(vals)
        if "training_video" in vals:
            # A new video starts with fresh progress
            self.env["lecturer.video.progress"].sudo().search(
                [("slide_id", "in", self.ids)]).unlink()
        return result
