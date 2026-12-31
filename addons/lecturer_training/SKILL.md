# Lecturer Training Addon

## What this addon does

This Odoo 18 application extends eLearning courses with uploaded MP4 videos, YouTube playback through the IFrame API, per-learner playback progress, sequential lesson/quiz locks, training roles, and progress administration.

## How the code is divided

- `__manifest__.py` declares the `website_slides` and `hr` dependencies, data files, and shared frontend assets.
- `__init__.py` imports `controllers` and `models`, making their route and ORM extensions load with the addon.
- `controllers/` serves the custom player and accepts progress reports; it also guards Odoo eLearning routes.
- `models/` defines the progress record and extends slides, employees, and binary streaming behavior.
- `security/` declares training roles and progress-model access rights.
- `views/` defines admin screens, menus, and the standalone video-player templates.
- `static/src/` contains addon-maintained browser code and styles; `static/lib/` contains the bundled Video.js player distribution for uploaded videos.

The current completion threshold is `COMPLETE_AT = 100` in `models/slide_slide.py`. Changing that constant affects progress completion and the sequential prerequisite checks that use it.

## Typical change paths

- Change progress storage or server validation in `models/video_progress.py` and `controllers/main.py`.
- Change lesson locks in `models/slide_slide.py` and `controllers/slides.py`; update `locks.js` only for the corresponding display behavior.
- Change the embedded player in `views/templates.xml` and `static/src/js/player.js`.
- Add a data file to the manifest's `data` list; add a shared frontend file to its `assets` list.

The browser UI is not the security boundary. Server routes, model methods, and protected binary streaming checks must continue to enforce access.
