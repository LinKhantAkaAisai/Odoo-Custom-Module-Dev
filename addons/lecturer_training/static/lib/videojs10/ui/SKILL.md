# Video.js UI Components

## What this code is

This folder contains individual UI modules from the bundled Video.js distribution. It includes reusable player interface elements such as play buttons, controls, time and progress displays, menus, captions, fullscreen, and volume components.

The bundled runtime imports these modules; the training addon does not call each module directly. They implement the uploaded-video player's vendor UI, not the addon's progress database or course-lock rules. Keep training-specific behavior in `static/src/` and `views/templates.xml`.

These are generated/vendor files. Avoid manual edits; update from the upstream distribution and retain the parent bundle's `LICENSE`.
