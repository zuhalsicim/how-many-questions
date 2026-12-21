# Changelog

All notable changes to `how-many-questions` are recorded in this file.

## [Unreleased]

### Added
- Top-level Python exports in `howmany` (`questions_needed`, `paired_power`, `detectable_loss`, `sign_test`, `lost_needed`, `cluster_design_effect`).
- Runnable examples (`examples/01_quickstart.py`, `examples/02_clustered_benchmarks.py`) verified in CI.
- `ARCHITECTURE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `NOTICE`, `.typos.toml`, `.github/pull_request_template.md`, and `scripts/check_spdx.py`.
- Workflow security (`zizmor`) and spell-check (`typos`) steps in `.github/workflows/ci.yml`.

## [1.0.2] - 2026-12-08

### Added
- Exact `Fraction` Kish design-effect floor (`--design-effect` and `--cluster-size`) for schema-clustered benchmarks.
- `--from LOST GAINED QUESTIONS` paired with explicit `--loss` so pilot differ rates remain unrounded while planning for a separate target drop.
- Plateau pullback candidate scan near `MOST_QUESTIONS` for high-differ-rate sawtooth regimes.

## [0.1.0] - 2026-12-01

### Added
- Initial standard-library implementation of `sign_test`, `lost_needed`, `power`, `questions_needed`, and `detectable_loss`, plus CLI (`python -m howmany`) and exhaustive small-`n` verification tests.
