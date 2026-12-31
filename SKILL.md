# Odoo Community Lab — Root Guide

## What this file is for

This is the repository-wide entry point for the folder guides. Start here to find the `SKILL.md` that explains the code you plan to change. Each guide describes the actual files and responsibilities in its directory.

## Guide index

### Addon collection

| Guide | What it explains |
|---|---|
| [`addons/SKILL.md`](addons/SKILL.md) | Addon discovery and the purpose of each addon under `addons/`. |

### `lecturer_training` addon

| Guide | What it explains |
|---|---|
| [`addons/lecturer_training/SKILL.md`](addons/lecturer_training/SKILL.md) | Addon architecture, dependencies, completion threshold, and change paths. |
| [`addons/lecturer_training/controllers/SKILL.md`](addons/lecturer_training/controllers/SKILL.md) | Embed/progress endpoints and the eLearning route overrides. |
| [`addons/lecturer_training/models/SKILL.md`](addons/lecturer_training/models/SKILL.md) | Slide, employee, binary-stream, and video-progress model code. |
| [`addons/lecturer_training/security/SKILL.md`](addons/lecturer_training/security/SKILL.md) | Instructor/admin groups and progress model access rights. |
| [`addons/lecturer_training/views/SKILL.md`](addons/lecturer_training/views/SKILL.md) | Lesson/employee/progress views, menus, and the active player templates. |
| [`addons/lecturer_training/static/SKILL.md`](addons/lecturer_training/static/SKILL.md) | Map of addon-maintained browser code versus bundled libraries. |
| [`addons/lecturer_training/static/src/SKILL.md`](addons/lecturer_training/static/src/SKILL.md) | Map of the custom CSS and JavaScript. |
| [`addons/lecturer_training/static/src/css/SKILL.md`](addons/lecturer_training/static/src/css/SKILL.md) | Locked-row styling in `locks.css`. |
| [`addons/lecturer_training/static/src/js/SKILL.md`](addons/lecturer_training/static/src/js/SKILL.md) | Lock refresh/click handling and uploaded/YouTube player tracking. |
| [`addons/lecturer_training/static/lib/SKILL.md`](addons/lecturer_training/static/lib/SKILL.md) | Vendor-library policy and licensing expectations. |
| [`addons/lecturer_training/static/lib/videojs10/SKILL.md`](addons/lecturer_training/static/lib/videojs10/SKILL.md) | Video.js entry point, generated chunks, translations, and license. |
| [`addons/lecturer_training/static/lib/videojs10/ui/SKILL.md`](addons/lecturer_training/static/lib/videojs10/ui/SKILL.md) | Reusable UI modules inside the Video.js distribution. |

### Other addon folders

| Guide | What it explains |
|---|---|
| [`addons/my_library/SKILL.md`](addons/my_library/SKILL.md) | Example library addon, its current scope, and module structure. |
| [`addons/my_library/models/SKILL.md`](addons/my_library/models/SKILL.md) | `library.book` fields and the workflows it does not yet implement. |
| [`addons/my_library/security/SKILL.md`](addons/my_library/security/SKILL.md) | Internal-user CRUD access for library books. |
| [`addons/my_library/views/SKILL.md`](addons/my_library/views/SKILL.md) | Library action/menus and use of Odoo's default views. |
| [`addons/test/SKILL.md`](addons/test/SKILL.md) | Intended location and current empty state of addon tests. |

## What is needed to work on this repository

- **Runtime:** Docker Compose starts Odoo 18 and PostgreSQL 16. The `addons/` folder is mounted into Odoo at `/mnt/extra-addons`; the Odoo config is mounted from `config/odoo.conf`.
- **Addon requirements:** each installable addon needs a `__manifest__.py`, package initializers that import its Python modules, and declared dependencies/data files. Addon-specific requirements are documented in that addon's root guide.
- **Database:** the local development database used in this workspace is `odoo-dev-custom`. Confirm the database name in your environment before running upgrade commands.
- **After code changes:** Python changes need the Odoo process to reload. XML/CSV data changes should be applied by upgrading the affected module. For the local `lecturer_training` module, the usual update is:

  ```powershell
  docker compose stop odoo
  docker compose run --rm odoo odoo -d odoo-dev-custom -u lecturer_training --stop-after-init --no-http
  docker compose up -d odoo
  ```

- **Browser changes:** hard-refresh the lesson page after updating JavaScript or CSS. The isolated player script is loaded directly from `views/templates.xml` with a cache-busting query version; update that version when changing the script.
- **Validation:** run the smallest relevant checks (Python syntax, `node --check`, XML parsing) and an Odoo module upgrade when applicable. `addons/test/` currently has no automated tests.
- **Generated/vendor files:** do not edit `__pycache__/` output. Avoid editing generated files in `static/lib/videojs10/`; use its upstream distribution and preserve its license.

## Required workflow for code changes

For each requested feature or bug fix:

1. Add or update a focused automated test that fails without the change and verifies the requested behavior.
2. Run that test, then run the relevant existing regression tests for the affected addon or feature area. Run the broader suite when practical; do not report the change as fully verified if relevant tests were skipped or failed.
3. If the Odoo test environment or an existing suite is unavailable, try the smallest practical alternative checks and clearly report what could not be tested. Do not claim tests passed when they were not run.
4. Update the `SKILL.md` guide(s) for the folders whose code or behavior changed. Keep their descriptions aligned with the implementation and note any workflow or threshold changes.
5. Add a dated entry to the root `CHANGELOG.md` for every requested code or documentation change. Summarize related changes together, describe the user-visible behavior or documentation added, and do not list generated cache/build noise.
6. Before finishing, check the diff and report which tests/checks ran and their results.

The test directory is currently empty. For a new Odoo feature, add tests using Odoo's addon test conventions in the affected addon rather than treating `addons/test/SKILL.md` as an existing test suite.

## Important training behavior

`lecturer_training` currently uses `COMPLETE_AT = 100` in `slide_slide.py`. The learner must reach that stored progress threshold to satisfy video prerequisites; a quiz lesson is completed through its quiz flow after the video prerequisite is met. Read the model and controller guides before changing tracking or locks, because browser behavior and server enforcement must stay consistent.
