# Addons Directory

## What this folder is for

`addons/` is the configured Odoo addons path for this workspace. Odoo discovers installable modules by finding addon folders with a `__manifest__.py`.

## Current contents

- `lecturer_training/` is the custom eLearning/training application. It extends `website_slides` and `hr`.
- `my_library/` is a small example application for library books. It depends on `base` and `web`.
- `test/` is currently a documentation-only placeholder for future addon tests; it is not an installable addon because it has no manifest.

Each addon owns its Python models, controllers, security declarations, views, and static assets. Keep separate business features in separate modules and declare module dependencies and XML/CSV load order in each manifest. `__pycache__/` folders are generated Python output and should not be edited or documented as source.
