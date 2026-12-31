# Training JavaScript

## `locks.js`

Finds course, fullscreen-sidebar, lesson-sidebar, and previous/next navigation rows; extracts slide IDs; and posts unique IDs to `/training/locks`. It uses the returned `locked` and `quiz_locked` lists to add lock styling, disables the relevant quiz links, and intercepts clicks in capture phase. It refreshes every four seconds so newly earned progress unlocks navigation without reloading. The server independently checks every protected route.

## `player.js`

Selects the uploaded-video branch when `#training-player` exists; otherwise it initializes the YouTube player. For uploaded video, it waits for media metadata when necessary, resumes from the server-provided `data-last`, and watches HTML media events. A seek more than 0.5 seconds past the credited maximum is reset to the last permitted time after the seek settles; `timeupdate` advances the local maximum only in small natural increments. It saves current time every five seconds while playing and on pause, end, or pagehide; the endpoint validates and persists it.

For YouTube, it loads YouTube's IFrame API (waiting for `onYouTubeIframeAPIReady` when needed), creates a controls-disabled iframe sized to the embed, and seeks to the saved resume point. It polls every 250 ms. A time increase that fits elapsed wall time is treated as natural and advances `maxWatched`; a jump beyond the watched maximum is sent back to `lastTime`. Progress is sent every five seconds of playback and on pause/end/pagehide. Pause/end/pagehide reports the credited maximum; periodic saves report the lower of current time and that maximum.

The YouTube overlay wires play/pause, center play, rewind by ten seconds, mute/unmute, volume via `setVolume()`, and fullscreen via the browser Fullscreen API. Its red watched bar is display-only, not a seek bar. The controls render in `views/templates.xml`.

The browser tracking protects the normal player experience. Server-side validation in `controllers/main.py` remains authoritative for stored progress and unlocks.
