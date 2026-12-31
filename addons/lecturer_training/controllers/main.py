from odoo import fields, http
from odoo.http import request

from ..models.slide_slide import COMPLETE_AT

MAX_SPEED = 2         # fastest playback speed offered by the player


class Training(http.Controller):

    def _get_progress(self, slide):
        Progress = request.env["lecturer.video.progress"].sudo()
        partner = request.env.user.partner_id
        progress = Progress.search(
            [("slide_id", "=", slide.id), ("partner_id", "=", partner.id)], limit=1)
        return progress or Progress.create({
            "slide_id": slide.id,
            "partner_id": partner.id,
            "last_ping": fields.Datetime.now(),
        })

    @http.route('/training/embed/<model("slide.slide"):slide>',
                type="http", auth="user", website=True)
    def embed(self, slide):
        channel = slide.channel_id
        if not (channel.is_member or channel.can_publish):
            return request.not_found()
        blocking = slide._get_blocking_lesson()
        if blocking:
            return request.render("lecturer_training.lesson_locked",
                                  {"blocking": blocking})
        progress = self._get_progress(slide) if channel.is_member else None
        return request.render("lecturer_training.video_embed",
                              {"slide": slide, "progress": progress})

    @http.route("/training/progress", type="json", auth="user")
    def save_progress(self, slide_id, position, duration):
        slide = request.env["slide.slide"].browse(int(slide_id)).exists()
        if not slide or not slide._has_trackable_video() or not slide.channel_id.is_member \
                or slide._is_locked():
            return {}
        progress = self._get_progress(slide)
        # Read from the file on the server; the browser's value is only a fallback
        duration = (slide.sudo().video_duration or progress.duration
                    or max(float(duration), 0.0))
        position = min(max(float(position), 0.0), duration)

        # The position can only move forward as fast as real time allows
        now = fields.Datetime.now()
        elapsed = (now - progress.last_ping).total_seconds() if progress.last_ping else 0
        allowed = progress.max_position + min(elapsed, 10) * MAX_SPEED
        max_position = max(progress.max_position, min(position, allowed))

        progress.write({
            "duration": duration,
            "max_position": max_position,
            "last_position": min(position, max_position),
            "last_ping": now,
        })
        if progress.percent >= COMPLETE_AT and not slide.question_ids:
            slide._action_mark_completed()
        return {"max_position": max_position, "percent": progress.percent}
