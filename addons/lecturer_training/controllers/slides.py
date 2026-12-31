from werkzeug.exceptions import Forbidden

from odoo import http
from odoo.http import request
from odoo.addons.website_slides.controllers.main import WebsiteSlides


class LockedSlides(WebsiteSlides):
    """Applies the sequential lock to Odoo's own eLearning routes."""

    def _fetch_slide(self, slide_id):
        # Used by the quiz, completion and content routes
        result = super()._fetch_slide(slide_id)
        slide = result.get("slide")
        if slide and slide._is_locked():
            return {"error": "slide_access"}
        return result

    @http.route("/training/locks", type="json", auth="user", website=True)
    def locks(self, slide_ids):
        """Which of these lessons are locked, for the lock icons."""
        slides = request.env["slide.slide"].browse(
            [int(i) for i in slide_ids]).exists()._filtered_access("read")
        locked = slides.filtered(lambda s: s._is_locked())
        quiz_locked = slides.filtered(lambda s: s._needs_video_first())
        return {"locked": locked.ids, "quiz_locked": quiz_locked.ids}

    @http.route()
    def slide_quiz_submit(self, slide_id, answer_ids):
        slide = request.env["slide.slide"].browse(int(slide_id)).exists()
        if slide and slide.has_access("read") and slide._needs_video_first():
            return {"error": "slide_access"}
        return super().slide_quiz_submit(slide_id, answer_ids)

    @http.route()
    def slide_view(self, slide, **kwargs):
        blocking = slide._get_blocking_lesson()
        if blocking:
            query = "?fullscreen=1" if kwargs.get("fullscreen") == "1" else ""
            return request.redirect(f"/slides/slide/{blocking.id}{query}")
        return super().slide_view(slide, **kwargs)

    @http.route()
    def slide_get_pdf_content(self, slide):
        if slide._is_locked():
            raise Forbidden()
        return super().slide_get_pdf_content(slide)

    @http.route()
    def slides_embed(self, slide_id, page="1", **kw):
        slide = request.env["slide.slide"].browse(slide_id).exists()
        if slide and slide._is_locked():
            return request.render("lecturer_training.lesson_locked",
                                  {"blocking": slide._get_blocking_lesson()})
        return super().slides_embed(slide_id, page=page, **kw)
