# Training Views and Templates

## `slide_views.xml`

Inherits Odoo's eLearning slide form. It makes `video_url` required for a video lesson only when no uploaded `training_video` is present, adds the Local Video binary field, and defines Courses, Lessons, and My Training actions/menus.

## `progress_views.xml`

Defines a read-only list of progress rows showing learner, course, lesson, percentage, milestone, and last activity; adds search/group-by options and the officer-only Progress menu.

## `hr_employee_views.xml`

Inherits the employee form, adjusts the related-user domain to permit portal users as a relation, and adds a system-administrator-only Training tab for the `training_role` field.

## `templates.xml`

Defines the standalone `video_embed` page. Uploaded MP4s use the Video.js web-component skin and `/web/content/slide.slide/<id>/training_video`; YouTube lessons render an IFrame API placeholder that `player.js` replaces with the API iframe. Both receive slide ID, track flag, saved maximum, and saved resume position as data attributes. The YouTube controls include a display-only watched bar, play/pause, rewind, mute, volume, and fullscreen. Inline CSS sizes the iframe and makes the controls responsive. The file also defines the locked-lesson page.

## `templates_old.xml`

Contains an older copy of the uploaded-video embed template. It is not listed in the current manifest's `data` files, so `templates.xml` is the active template source. Check references before removing the legacy copy.

Changes to XML data-loaded views/templates require upgrading the addon; the embedded player JavaScript is separately cache-busted in the active template URL.
