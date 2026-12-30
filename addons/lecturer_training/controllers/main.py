from odoo import fields, http
from odoo.http import request

COMPLETE_AT = 90      # percent needed to complete a lesson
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
        progress = self._get_progress(slide) if channel.is_member else None
        return request.render("lecturer_training.video_embed",
                              {"slide": slide, "progress": progress})

    @http.route("/training/progress", type="json", auth="user")
    def save_progress(self, slide_id, position, duration):
        slide = request.env["slide.slide"].browse(int(slide_id)).exists()
        if not slide or not slide.training_video or not slide.channel_id.is_member:
            return {}
        progress = self._get_progress(slide)
        duration = progress.duration or max(float(duration), 0.0)
        position = min(max(float(position), 0.0), duration)

        # The position can only move forward as fast as real time allows
        now = fields.Datetime.now()
        elapsed = (now - progress.last_ping).total_seconds() if progress.last_ping else 0
        allowed = progress.max_position + min(elapsed, 10) * MAX_SPEED + 1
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
