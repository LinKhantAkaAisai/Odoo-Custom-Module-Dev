(function () {
    "use strict";
    const youtube = document.getElementById("training-youtube-player");

    if (youtube) {
        trackYoutubeVideo(youtube);
        return;
    }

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

    function trackYoutubeVideo(element) {
        const slideId = Number(element.dataset.slideId);
        const track = element.dataset.track === "1";
        let maxWatched = Number(element.dataset.max) || 0;
        const resumeAt = Number(element.dataset.last) || 0;
        let player;
        let lastTime = Math.min(resumeAt, maxWatched);
        let lastSampleAt = 0;
        let lastSavedAt = 0;
        const toggle = document.getElementById("training-youtube-toggle");
        const centerToggle = document.getElementById("training-youtube-center");
        const playerContainer = element.parentElement;
        const rewind = document.getElementById("training-youtube-rewind");
        const mute = document.getElementById("training-youtube-mute");
        const volume = document.getElementById("training-youtube-volume");
        const fullscreen = document.getElementById("training-youtube-fullscreen");
        const progress = document.getElementById("training-youtube-progress");
        const progressTrack = progress.parentElement;
        const timeLabel = document.getElementById("training-youtube-time");

        function save(position) {
            const duration = player.getDuration();
            if (!track || !duration) {
                return;
            }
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

        function formatTime(seconds) {
            const minutes = Math.floor(seconds / 60);
            return `${minutes}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
        }

        function syncAudioControls() {
            const isMuted = player.isMuted();
            mute.classList.toggle("is-muted", isMuted);
            mute.setAttribute("aria-label", isMuted ? "Unmute video" : "Mute video");
            volume.value = String(player.getVolume());
        }

        function updateControls(time, duration, state) {
            const watched = track ? maxWatched : time;
            const percent = duration ? Math.min(100, watched * 100 / duration) : 0;
            progress.style.width = `${percent}%`;
            progressTrack.setAttribute("aria-valuenow", String(Math.round(percent)));
            timeLabel.textContent = `${formatTime(time)} / ${formatTime(duration)}`;
            const playing = state === window.YT.PlayerState.PLAYING;
            const actionLabel = playing ? "Pause video" : "Play video";
            playerContainer.classList.toggle("is-playing", playing);
            toggle.setAttribute("aria-label", actionLabel);
            centerToggle.setAttribute("aria-label", actionLabel);
        }

        function createPlayer() {
            player = new window.YT.Player(element.id, {
                width: "100%",
                height: "100%",
                videoId: element.dataset.videoId,
                playerVars: {
                    controls: 0,
                    disablekb: 1,
                    iv_load_policy: 3,
                    origin: window.location.origin,
                    playsinline: 1,
                    rel: 0,
                },
                events: {
                    onReady: function () {
                        const frame = player.getIframe();
                        frame.style.width = "100%";
                        frame.style.height = "100%";
                        syncAudioControls();
                        if (resumeAt > 0) {
                            player.seekTo(Math.min(resumeAt, maxWatched), true);
                        }
                        updateControls(0, player.getDuration(), window.YT.PlayerState.CUED);
                    },
                    onStateChange: function (event) {
                        if (event.data === window.YT.PlayerState.PLAYING) {
                            lastTime = player.getCurrentTime();
                            lastSampleAt = Date.now();
                        } else if (event.data === window.YT.PlayerState.PAUSED) {
                            save(maxWatched);
                        } else if (event.data === window.YT.PlayerState.ENDED) {
                            const endedAt = player.getCurrentTime();
                            if (track && endedAt > maxWatched + 1.25) {
                                player.seekTo(maxWatched, true);
                                player.playVideo();
                                return;
                            }
                            save(maxWatched);
                        }
                        updateControls(
                            player.getCurrentTime(), player.getDuration(), event.data);
                    },
                },
            });
        }

        function togglePlayback() {
            if (!player) {
                return;
            }
            if (player.getPlayerState() === window.YT.PlayerState.PLAYING) {
                player.pauseVideo();
            } else {
                player.playVideo();
            }
        }
        toggle.addEventListener("click", togglePlayback);
        centerToggle.addEventListener("click", togglePlayback);
        rewind.addEventListener("click", function () {
            if (player) {
                player.seekTo(Math.max(0, player.getCurrentTime() - 10), true);
            }
        });
        mute.addEventListener("click", function () {
            if (!player) {
                return;
            }
            if (player.isMuted()) {
                player.unMute();
            } else {
                player.mute();
            }
            syncAudioControls();
        });
        volume.addEventListener("input", function () {
            if (player) {
                player.setVolume(Number(volume.value));
            }
        });
        fullscreen.addEventListener("click", async function () {
            if (document.fullscreenElement) {
                await document.exitFullscreen();
            } else if (playerContainer.requestFullscreen) {
                await playerContainer.requestFullscreen();
            }
        });
        document.addEventListener("fullscreenchange", function () {
            const isFullscreen = document.fullscreenElement === playerContainer;
            playerContainer.classList.toggle("is-fullscreen", isFullscreen);
            fullscreen.setAttribute(
                "aria-label", isFullscreen ? "Exit full screen" : "Enter full screen");
        });

        if (window.YT && window.YT.Player) {
            createPlayer();
        } else {
            const previousCallback = window.onYouTubeIframeAPIReady;
            window.onYouTubeIframeAPIReady = function () {
                if (typeof previousCallback === "function") {
                    previousCallback();
                }
                createPlayer();
            };
            const script = document.createElement("script");
            script.src = "https://www.youtube.com/iframe_api";
            document.head.appendChild(script);
        }

        setInterval(function () {
            if (!player || player.getPlayerState() !== window.YT.PlayerState.PLAYING) {
                return;
            }
            const now = Date.now();
            const time = player.getCurrentTime();
            const elapsed = (now - lastSampleAt) / 1000;
            const advancedNaturally = time > lastTime && time - lastTime <= elapsed * 2.5 + 0.75;

            if (track && time > maxWatched + 0.75 && !advancedNaturally) {
                player.seekTo(lastTime, true);
                lastSampleAt = now;
                return;
            }
            if (advancedNaturally) {
                maxWatched = Math.max(maxWatched, time);
            }
            lastTime = time;
            lastSampleAt = now;
            updateControls(time, player.getDuration(), player.getPlayerState());
            if (now - lastSavedAt >= 5000) {
                save(Math.min(time, maxWatched));
                lastSavedAt = now;
            }
        }, 250);
        setInterval(function () {
            if (player && player.getPlayerState() !== window.YT.PlayerState.PLAYING) {
                updateControls(
                    player.getCurrentTime(), player.getDuration(), player.getPlayerState());
            }
        }, 1000);
        window.addEventListener("pagehide", function () {
            if (player) {
                save(maxWatched);
            }
        });
    }
})();
