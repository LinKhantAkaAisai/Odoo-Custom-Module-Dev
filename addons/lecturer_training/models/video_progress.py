from odoo import api, fields, models


class VideoProgress(models.Model):
    _name = "lecturer.video.progress"
    _description = "Lecturer Video Progress"
    _order = "last_ping desc"

    slide_id = fields.Many2one("slide.slide", string="Lesson",
                               required=True, ondelete="cascade", index=True)
    channel_id = fields.Many2one(related="slide_id.channel_id", string="Course", store=True)
    partner_id = fields.Many2one("res.partner", string="Lecturer",
                                 required=True, ondelete="cascade", index=True)
    duration = fields.Float("Duration (s)")
    max_position = fields.Float("Watched up to (s)")
    last_position = fields.Float("Resume at (s)")
    last_ping = fields.Datetime("Last activity")
    percent = fields.Float("Watched %", compute="_compute_percent", store=True,
                           aggregator="avg")
    milestone = fields.Selection(
        [("0", "Under 25%"), ("25", "25%"), ("50", "50%"),
         ("75", "75%"), ("100", "100%")],
        compute="_compute_percent", store=True)

    _sql_constraints = [
        ("slide_partner_uniq", "unique(slide_id, partner_id)",
         "One progress record per lecturer and lesson."),
    ]

    @api.depends("max_position", "duration")
    def _compute_percent(self):
        for record in self:
            percent = 0.0
            if record.duration:
                percent = min(100.0, record.max_position * 100 / record.duration)
            record.percent = percent
            # 99.5 allows for rounding at the very end of a video
            record.milestone = "100" if percent >= 99.5 else str(int(percent // 25) * 25)
