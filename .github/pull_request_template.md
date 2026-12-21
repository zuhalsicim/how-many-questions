## Summary

- What problem or failure mode does this change address?
- How was it verified?

## Checklist

- [ ] `python scripts/check_spdx.py` passes
- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy`, `vulture`, and `PYTHONPATH=. lint-imports` pass
- [ ] `pytest -q` and `examples/*.py` pass
