# Architecture

`how-many-questions` is a zero-dependency Python package and CLI that computes exact two-sided sign-test (exact McNemar) statistical power, required question counts, and minimum detectable accuracy drops for paired model or solver evaluations.

## Subsystem Overview

```mermaid
flowchart LR
  CLI["howmany/__main__.py<br/>CLI parser & input validation"] --> API["howmany/__init__.py<br/>Public Python API"]
  API --> POW["howmany/power.py<br/>Exact paired trinomial engine"]
  POW --> PASCAL["_LostNeeded<br/>Exact-integer Pascal recurrence"]
  POW --> BINOM["_binomial / _terms<br/>Peak-outward 1e-18 tail-bounded walk"]
  POW --> DEFF["_independent_questions<br/>Exact Fraction Kish design-effect floor"]
```

## Module Responsibilities

| Path | Lines | Responsibility |
| :--- | ---: | :--- |
| `howmany/power.py` | <390 | Exact two-sided `sign_test`, Pascal-recurrence critical loss thresholds (`_LostNeeded` / `lost_needed`), peak-outward binomial summation (`power`), doubling-plus-bisection sample-size search (`questions_needed`), loss bisection (`detectable_loss`), and exact `Fraction` Kish design-effect scaling (`cluster_design_effect`). |
| `howmany/__main__.py` | <215 | Command-line interface (`how-many-questions` / `python -m howmany`), converting percentage points and raw `(lost, gained, total)` pilot counts (`--from`) into unrounded fractions and refusing impossible plans before computation. |
| `howmany/__init__.py` | <40 | Top-level re-exports (`questions_needed`, `paired_power`, `detectable_loss`, `sign_test`, `lost_needed`, `cluster_design_effect`) while keeping `howmany.power` importable as a submodule. |
| `tests/` | 3 files | `test_power.py` (exhaustive small-`n` state enumeration within `1e-12` and direct `sign_test` scans), `test_cli.py` (executes every `$ python -m howmany` fenced block in `README.md`), and `test_examples.py` (verifies `examples/*.py` and `scripts/check_spdx.py`). |

## Key Invariants

1. **Zero runtime dependencies:** Uses only Python's standard library (`math`, `fractions`, `functools`, `argparse`), avoiding `numpy` or `scipy` installs in lightweight CI gates.
2. **Exact integer critical thresholds:** `_LostNeeded` advances `C(d + 1, j) = C(d, j) + C(d, j - 1)` in arbitrary-precision Python integers so critical `lost` counts never drift by 1 near `alpha = 0.05`.
3. **Bounded binomial tail truncation:** `_terms` walks outward from the binomial mode `floor((n + 1) * p)` and stops only when the geometric upper bound `c * r / (1 - r)` on the entire remaining tail falls below `1e-18`.
4. **Strict layer boundary:** `import-linter` enforces that `howmany.power` never imports `howmany.__main__`.

## Extending the Package

1. **Adding a new statistical helper (for example, pilot differ-rate confidence intervals):**
   - Implement the pure standard-library function in `howmany/power.py` (or a sibling submodule under `howmany/` if `power.py` approaches 400 lines) with full `mypy --strict` annotations.
   - Re-export it in `howmany/__init__.py` and add an exhaustive small-`n` or closed-form verification test in `tests/test_power.py`.
2. **Adding a new CLI option:**
   - Validate inputs inside `_check` in `howmany/__main__.py` before running any binomial search so invalid combinations exit with code `2` and a clear unit-aware message.
   - Add both positive and negative CLI cases in `tests/test_cli.py`, and record the design trade-off in `DECISIONS.md`.
