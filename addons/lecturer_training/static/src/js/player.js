(function () {
    "use strict";
    const video = document.getElementById("training-player");
    const slideId = Number(video.dataset.slideId);
    const track = video.dataset.track === "1";   // only course attendees are tracked
    let maxWatched = Number(video.dataset.max) || 0;
    const resumeAt = Number(video.dataset.last) || 0;

    let current = 0;   // where playback really is, updated as the video plays

    function resume() {
        if (resumeAt < video.duration - 2) {
            current = resumeAt;
            video.currentTime = resumeAt;
        }
    }
    if (video.readyState >= 1) {
        resume();
    } else {
        video.addEventListener("loadedmetadata", resume, { once: true });
    }

    // Rewinding is free. Jumping past the watched point sends the video
    // back to where it was playing.
    let lastTime = Math.min(resumeAt, maxWatched);

    let blocked = false;   // true while the playhead is past the watched point
    let wasPlaying = false;

    video.addEventListener("seeking", () => {
        const ahead = video.currentTime > maxWatched + 0.5;
        if (ahead && !blocked) {
            wasPlaying = !video.paused;
        }
        blocked = ahead;
    });

    // Jump back only after the forward seek has finished. Moving the video
    // during "seeking" can leave the controls stuck at the forward position.
    video.addEventListener("seeked", () => {
        if (blocked) {
            setTimeout(() => {
                video.currentTime = lastTime;
                // Seeking to the very end pauses the video, so start it again
                if (wasPlaying && video.paused) {
                    video.play();
                }
            }, 0);
        }
    });

    video.addEventListener("timeupdate", () => {
        const time = video.currentTime;
        if (video.seeking || blocked) {
            return;
        }
        if (time > maxWatched && time - maxWatched < 2) {
            maxWatched = time;
        }
        if (time <= maxWatched) {
            lastTime = time;
        }
    });

    function save() {
        const duration = video.duration;
        if (!duration || blocked) {
            return;
        }
        // Once at the end, report the full watched length
        const position = video.ended ? maxWatched : video.currentTime;
        fetch("/training/progress", {
            method: "POST",
            keepalive: true,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                jsonrpc: "2.0",
                method: "call",
                params: { slide_id: slideId, position: position, duration: duration },
            }),
        });
    }

    setInterval(() => {
        if (!video.paused) {
            save();
        }
    }, 5000);
    video.addEventListener("pause", save);
    video.addEventListener("ended", save);
    window.addEventListener("pagehide", save);
})();
