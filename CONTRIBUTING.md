# Contributing

Setup, verification commands, and engineering rules for `how-many-questions`. Design rationale and rejected alternatives live in [DECISIONS.md](DECISIONS.md); module boundaries live in [ARCHITECTURE.md](ARCHITECTURE.md).

## Local Setup and Verification

Requires Python 3.12 or newer. The package itself has zero runtime dependencies.

```bash
python -m venv .venv
. .venv/bin/activate                  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pip install -e .

python scripts/check_spdx.py
ruff check .
ruff format --check .
mypy
vulture
PYTHONPATH=. lint-imports
python examples/01_quickstart.py
python examples/02_clustered_benchmarks.py
pytest -q
```

You can also run workflow and spelling checks locally with `uv`:

```bash
uvx zizmor .github/workflows
uvx typos
```

## Change Guidelines

- **Keep runtime dependencies empty:** `howmany` uses only the Python standard library.
- **Keep modules focused (<400 lines):** Split new functionality into focused modules rather than growing a single file past 400 lines, and mirror every module under `tests/`.
- **SPDX headers:** Every `.py` file must start with the 2-line header enforced by `scripts/check_spdx.py`:
  ```python
  # Copyright 2026 Zuhal Karadavut
  # SPDX-License-Identifier: Apache-2.0
  ```
- **README CLI blocks are tested:** `tests/test_cli.py` executes every fenced block in `README.md` beginning with `$ python -m howmany ` and compares stdout line by line.
- **Document decisions:** Record any new flag, cap, or numerical threshold in `DECISIONS.md` along with the alternative that was rejected.
