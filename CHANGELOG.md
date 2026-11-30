# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-11-30

First release.

### Added

- `skills/sysdesign-blueprint`: the agent skill. `SKILL.md` with the six style rules and the brief → generate → render → check → review workflow.
- References: style rules, five layouts (lane overview, medallion row, closed loop, delivery spine, roadmap), personas and RBAC patterns, a review checklist drawn from a real review round.
- Scripts: `blueprint.py` renders a figure from a JSON spec (`spine` and `canvas` layouts), `render_png.py` (HTML → PNG, headless Chromium, 2x), `check_figure.py` (banned content and geometry checks), `capture_mp4.py` (animated HTML → MP4), `make_timelapse.py` (build-up GIF).
- 41 tool logos with a trademark note.
- Face-detect MLOps example: five figures, specs that rebuild the overview and the delivery flow, and a demo GIF.
- English and Vietnamese READMEs, CI (validation, checks, README parity, package contents) and a tag-driven release workflow with optional npm publishing.
