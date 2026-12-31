# Training Static Assets

## `src/` — addon-maintained browser code

Contains `locks.css`, `locks.js`, and `player.js`. The manifest registers the lock CSS and JS in `web.assets_frontend`. The standalone player script is loaded directly from the embed QWeb template, because it runs in that isolated player page.

## `lib/` — bundled player dependency

Contains the Video.js 10 browser distribution used by the uploaded-MP4 player. Its generated modules and UI are vendor code; the addon-specific tracking remains in `src/js/player.js`.

When changing direct script URLs in the template, update the cache-busting query version. Do not copy generated cache files into this tree.
