# Changelog

All notable changes to ClearTelemetry are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com); versions follow [Semantic Versioning](https://semver.org).

## [0.2.0] - 2026-12-28

### Added
- Professional README: demo image, features table, privacy guarantees, FAQ, roadmap
- New banner, demo screenshot, and social card (clean geometric design, reproducible via `assets/make_assets.py`)
- Launch video (16:9 + vertical) with English voiceover and captions
- `--version` flag; richer `--help` with examples and exit codes
- `CHANGELOG.md`, `SECURITY.md`, `CONTRIBUTING.md`, GitHub issue templates
- Package metadata: keywords, classifiers, project URLs

### Changed
- Running with no path now prints help and exits with code 2

## [0.1.0] - 2026-12-28

### Added
- First release: local-only scan of desktop app config/log/data files
- Eight telemetry signal categories, opt-out detection, trust score /100 with grade
- Plain-English and JSON reports — categories and counts only, never contents or secrets
- Bundled demo app, 7 tests, MIT license
