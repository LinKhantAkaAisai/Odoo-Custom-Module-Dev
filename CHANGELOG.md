# Changelog

This file records user-visible code, behavior, and documentation changes in this repository. Entries are newest first and grouped by date.

## 2026-12-31

### Added

- Added YouTube playback tracking through the YouTube IFrame Player API alongside existing uploaded-MP4 tracking. Progress is sent to Odoo and used by lesson/quiz prerequisite checks.
- Added custom YouTube player controls and responsive sizing, including play/pause, rewind, mute, volume, and fullscreen toggle.
- Added repository-root and folder-level `SKILL.md` guides describing addon folders and the specific code responsibilities.
- Documented the requirement to add focused tests, run relevant regression coverage, update affected skill guides, and add a changelog entry for future changes.
