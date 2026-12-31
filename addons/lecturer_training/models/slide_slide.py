import base64
import struct

from markupsafe import Markup

from odoo import api, fields, models

COMPLETE_AT = 100  # percent of a video needed to finish it
OFFICER = "website_slides.group_website_slides_officer"


def mp4_duration(data):
    """Length in seconds from the MP4 header, or 0 if it cannot be read."""
    start = data.find(b"mvhd")
    if start < 0:
        return 0.0
    try:
        if data[start + 4] == 1:
            scale, length = struct.unpack_from(">IQ", data, start + 24)
        else:
            scale, length = struct.unpack_from(">II", data, start + 16)
    except (IndexError, struct.error):
        return 0.0
    return length / scale if scale else 0.0


class Slide(models.Model):
    _inherit = "slide.slide"

    training_video = fields.Binary(string="Training Video (MP4)", attachment=True)
    video_duration = fields.Float(compute="_compute_video_duration", store=True)

    @api.depends("training_video")
    def _compute_video_duration(self):
        for slide in self:
            content = slide.with_context(bin_size=False).training_video
            slide.video_duration = mp4_duration(base64.b64decode(content)) if content else 0.0

    def _has_training_video(self):
        self.ensure_one()
        # bin_size reads only the size, not the whole file
        return bool(self.with_context(bin_size=True).training_video)

    def _has_trackable_video(self):
        self.ensure_one()
        return self._has_training_video() or (
            self.slide_category == "video"
            and self.video_source_type == "youtube"
            and bool(self.youtube_id)
        )

    # ------------------------------------------------------------------
    # Sequential lock
    # ------------------------------------------------------------------
    def _get_blocking_lesson(self):
        """The first earlier video lesson the current user has not finished."""
        self.ensure_one()
        channel = self.channel_id
        if self.env.user.has_group(OFFICER) or channel.can_publish:
            return self.browse()
        lessons = self.sudo().search([
            ("channel_id", "=", channel.id),
            ("is_category", "=", False),
            ("is_published", "=", True),
        ])  # default order is the course order
        finished = self.env["lecturer.video.progress"].sudo().search([
            ("channel_id", "=", channel.id),
            ("partner_id", "=", self.env.user.partner_id.id),
            ("percent", ">=", COMPLETE_AT),
        ]).slide_id
        for lesson in lessons:
            if lesson.id == self.id:
                break
            if lesson._has_trackable_video() and lesson not in finished:
                return lesson
        return self.browse()

    def _needs_video_first(self):
        """True while a learner has not watched this lesson's own video."""
        self.ensure_one()
        if not self._has_trackable_video() or self.env.user.has_group(OFFICER) \
                or self.channel_id.can_publish:
            return False
        return not self.env["lecturer.video.progress"].sudo().search_count([
            ("slide_id", "=", self.id),
            ("partner_id", "=", self.env.user.partner_id.id),
            ("percent", ">=", COMPLETE_AT),
        ])

    def _is_locked(self):
        return bool(self._get_blocking_lesson())

    def _action_mark_completed(self):
        # Covers every route that completes a lesson, including quizzes
        unlocked = self.filtered(lambda slide: not slide._is_locked())
        return super(Slide, unlocked)._action_mark_completed()

    def _read_format(self, fnames, load="_classic_read"):
        # Lecturers must not fetch the file through RPC reads either
        result = super()._read_format(fnames, load)
        if not self.env.su and not self.env.user.has_group(OFFICER):
            for values in result:
                if values.get("training_video"):
                    values["training_video"] = False
        return result

    # ------------------------------------------------------------------
    # Player
    # ------------------------------------------------------------------
    @api.depends("slide_category", "google_drive_id", "video_source_type",
                 "youtube_id", "training_video")
    def _compute_embed_code(self):
        super()._compute_embed_code()
        for slide in self:
            if slide._has_trackable_video():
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
            if slide._has_training_video() and slide.slide_category == "video":
                # Reuse Odoo's iframe-based viewer for our local video
                slide.video_source_type = "google_drive"

    @api.depends("training_video", "video_url", "slide_category",
                 "video_source_type", "youtube_id")
    def _compute_mark_complete_actions(self):
        super()._compute_mark_complete_actions()
        for slide in self:
            if slide._has_trackable_video():
                # Opening the lesson or clicking a button must not complete it
                slide.can_self_mark_completed = False

    def write(self, vals):
        result = super().write(vals)
        if "training_video" in vals or "video_url" in vals:
            # A changed video starts with fresh progress
            self.env["lecturer.video.progress"].sudo().search(
                [("slide_id", "in", self.ids)]).unlink()
        return result
