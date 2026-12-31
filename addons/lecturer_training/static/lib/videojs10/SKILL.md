# Video.js 10 Distribution

## What the files do

- `video.js` is the browser entry point loaded by `views/templates.xml` for an uploaded MP4. It provides the web-component player and skin used around the native `<video>` element.
- Hashed JavaScript chunks contain split player functionality such as media state, controls, playback, layouts, and support helpers. Their filenames are generated build output.
- Language chunks provide localized strings; `i18n.js` and related bundles support the distribution's translation behavior.
- `ui/` contains separate UI component modules used by the library.
- `LICENSE` records the Video.js Apache 2.0 license and trademark notice.

The custom progress checks, server requests, and YouTube controls are implemented outside this bundle in `static/src/js/player.js`. Avoid hand-editing hashed chunks; update from the upstream build and preserve the license.
