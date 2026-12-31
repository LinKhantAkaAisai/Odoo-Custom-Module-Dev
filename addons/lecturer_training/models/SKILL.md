# Training Models

## `slide_slide.py`

Extends Odoo's `slide.slide` model:

- Adds `training_video` for an attached MP4 and computed `video_duration`.
- `mp4_duration()` reads the MP4 `mvhd` movie-header duration, supporting both header versions; `_compute_video_duration()` stores it. `_has_training_video()` checks whether an upload exists without loading the complete binary when only presence is needed.
- `_has_trackable_video()` treats an uploaded MP4 or a YouTube lesson with a recognized `youtube_id` as progress-tracked.
- `_get_blocking_lesson()`, `_needs_video_first()`, and `_is_locked()` apply course-order prerequisites using the current user's saved progress and `COMPLETE_AT` (currently 100%).
- `_action_mark_completed()` only permits Odoo completion for slides whose earlier prerequisites are satisfied. `_compute_mark_complete_actions()` disables Odoo's manual self-complete action for tracked videos so opening a lesson cannot bypass watching.
- `_read_format()` prevents ordinary non-officer users from reading the uploaded binary through ORM reads.
- `_compute_embed_code()` routes tracked videos through the addon embed page. `_compute_video_source_type()` presents an uploaded local video through Odoo's existing video/iframe flow. The YouTube source type and `youtube_id` continue to come from Odoo's `website_slides` implementation.
- `write()` deletes old progress when the uploaded file or video URL changes, so progress for a previous source is not reused for a different video.

## `video_progress.py`

Defines `lecturer.video.progress`, with a SQL uniqueness constraint for one row per slide and partner. It stores duration, furthest watched position, resume position, and last activity. `percent` is computed as `min(100, max_position * 100 / duration)`; `milestone` groups progress into 25% bands, with 99.5% or higher displayed as the 100% milestone. This milestone rounding is separate from the slide completion threshold, which is currently 100%.

## `hr_employee.py`

Adds a system-administrator-only `training_role` selection to employees. It grants the Instructor or Training Admin group to the employee's internal user, revokes old training/eLearning groups when role, user, or active status changes, and rejects external users assigned a training role.

## `ir_binary.py`

Extends `ir.binary` streaming. When `/web/content` requests a protected slide video or related attachment, it checks course membership/publisher access for uploaded files and rejects access if the sequential lesson lock is active.

`models/__init__.py` imports all four model files so Odoo registers them.
