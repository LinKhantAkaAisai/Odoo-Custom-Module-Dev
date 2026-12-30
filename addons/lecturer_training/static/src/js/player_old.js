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

    video.addEventListener("seeking", () => {
        if (video.currentTime > maxWatched + 0.5) {
            video.currentTime = lastTime;
        }
    });

    video.addEventListener("timeupdate", () => {
        const time = video.currentTime;
        if (video.seeking) {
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
        if (!duration) {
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
