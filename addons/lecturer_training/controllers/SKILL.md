# Training Controllers

## Files and behavior

### `main.py`

- `_get_progress(slide)` finds or creates one `lecturer.video.progress` row for the current partner and slide. It uses `sudo()` because learner progress is managed by the controller rather than direct model access.
- `/training/embed/<slide>` requires an authenticated user, checks course membership or publisher access, checks whether an earlier video blocks the lesson, then renders `lecturer_training.video_embed`.
- `/training/progress` is an authenticated JSON route called by both players with `slide_id`, `position`, and `duration`. It rejects missing/non-trackable slides, non-members, and locked lessons. Uploaded MP4s use Odoo's computed `video_duration` when available; YouTube uses the submitted duration until a stored duration exists. It clamps submitted position to duration and limits forward progress using elapsed time and `MAX_SPEED = 2`, with elapsed time capped at ten seconds per request.
- The route writes `duration`, `max_position`, `last_position`, and `last_ping`. The maximum never moves backward; the resume position is bounded by the validated maximum. Its JSON response returns the accepted `max_position` and computed percent.
- After writing progress, the route automatically marks a lesson complete at the current `COMPLETE_AT` (100%) only when that lesson has no quiz questions. A lesson with questions becomes eligible for its quiz but is completed through the quiz flow.

### `slides.py`

`LockedSlides` extends Odoo's `WebsiteSlides` controller. It returns access errors for locked slide-fetch operations, reports lesson and quiz lock IDs through `/training/locks`, blocks quiz submission until the video's prerequisite is met, redirects learners to the first blocking lesson, and denies locked PDF/embed access.

## Maintenance guidance

Keep authentication, membership checks, input bounds, and lock enforcement server-side. The JavaScript lock indicators only improve the interface; they do not replace these route checks. When changing a lock rule, check all overridden routes as well as `slide.slide` model methods.
