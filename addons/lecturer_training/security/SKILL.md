# Training Security

## `training_groups.xml`

Creates the Lecturer Training module category and two groups:

- Instructor implies Odoo's `website_slides.group_website_slides_officer`.
- Training Admin implies Instructor and Odoo's `website_slides.group_website_slides_manager`.

## `ir.model.access.csv`

Defines access to `lecturer.video.progress`. The current officer row permits reading and unlinking progress records, but not creating or writing them directly. Normal learner progress is created/updated by the authenticated controller, which uses the ORM with `sudo()` after checking the learner and slide.

## Security review checklist

When adding a model or route, review model access, group membership, record ownership, course membership, and lock checks together. Hiding a menu or disabling a browser click is not an authorization check.
