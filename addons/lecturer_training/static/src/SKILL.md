# Training Frontend Source

This is the addon-maintained browser source, as distinct from the third-party player build in `static/lib/`.

- `css/locks.css` styles locked course and lesson links.
- `js/locks.js` asks the server for lock state and updates lesson navigation.
- `js/player.js` handles uploaded-video resume/progress plus YouTube IFrame API playback, the custom controls, and YouTube progress reporting.

The manifest bundles the lock assets into Odoo's shared website frontend. `player.js` is loaded by the isolated embed page in `views/templates.xml`; keep its direct URL's cache version current.
