/** Lock icons and blocked clicks for eLearning lessons.
 *  Display only: the server enforces the lock itself. */
(function () {
    "use strict";
    // Lesson rows in the fullscreen sidebar, course page and lesson page
    const ROWS = [
        ".o_wslides_fs_sidebar_list_item[data-id]",
        "a.o_wslides_js_slides_list_slide_link",
        ".o_wslides_lesson_aside_list_link", // lesson page sidebar
        "a.o_wslides_nav_button", // its Prev and Next buttons
    ].join(",");

    function linkOf(row) {
        const link = row.matches("a") ? row : row.querySelector("a[href]");
        return (link && link.getAttribute("href")) || "";
    }

    function lessonId(row) {
        // Only the fullscreen sidebar has a reliable data-id. On the lesson
        // page Odoo puts the open lesson's id on every row, so use the link.
        if (row.matches(".o_wslides_fs_sidebar_list_item")) {
            return Number(row.dataset.id);
        }
        const match = linkOf(row).match(/\/slides\/slide\/(?:[^/?#]*-)?(\d+)/);
        return match ? Number(match[1]) : 0;
    }

    function setLocked(row, locked) {
        if (row.classList.contains("o_training_locked") === locked) {
            return;
        }
        row.classList.toggle("o_training_locked", locked);
        // A course page row keeps its icon beside the link, not inside it
        const holder = row.querySelector("i.fa") ? row : (row.closest("li") || row);
        const icon = holder.querySelector("i.fa");
        if (icon) {
            icon.classList.toggle("o_training_icon", locked);
        }
        row.title = locked ? "Locked: finish the earlier video first" : "";
        // Odoo's next and previous arrows skip rows without access
        if (row.dataset.canAccess !== undefined) {
            if (locked) {
                row.dataset.trainingAccess = row.getAttribute("data-can-access");
                row.setAttribute("data-can-access", "False");
            } else {
                row.setAttribute("data-can-access", row.dataset.trainingAccess);
            }
        }
    }

    async function refresh() {
        const rows = [...document.querySelectorAll(ROWS)].filter(lessonId);
        if (!rows.length) {
            return;
        }
        const response = await fetch("/training/locks", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                jsonrpc: "2.0",
                method: "call",
                params: { slide_ids: [...new Set(rows.map(lessonId))] },
            }),
        });
        const { result } = await response.json();
        if (!result) {
            return; // for example, a visitor who is not logged in
        }
        for (const row of rows) {
            const id = lessonId(row);
            // A quiz listed under a video waits for that same video
            const miniQuiz = row.dataset.isQuiz === "1"
                || (row.matches("a") && linkOf(row).includes("#lessonQuiz"));
            setLocked(row, result.locked.includes(id)
                || (miniQuiz && result.quiz_locked.includes(id)));
        }
    }

    // Capture phase: stop the click before Odoo sees it
    document.addEventListener("click", (ev) => {
        if (ev.target.closest(".o_training_locked")) {
            ev.preventDefault();
            ev.stopImmediatePropagation();
        }
    }, true);

    function start() {
        refresh();
        setInterval(refresh, 4000); // unlocks without reloading the page
    }
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start);
    } else {
        start();
    }
})();
