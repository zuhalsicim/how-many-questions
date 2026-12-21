# Copyright 2026 Zuhal Karadavut
# SPDX-License-Identifier: Apache-2.0

"""Verify top-level package exports, SPDX check script, and runnable examples."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import howmany

ROOT = Path(__file__).resolve().parents[1]


def test_top_level_exports_work() -> None:
    assert howmany.questions_needed(85 / 1034, 33 / 1034) == 668
    assert round(100 * howmany.paired_power(200, 85 / 1034, 33 / 1034), 1) == 26.9
    assert howmany.lost_needed(85, 0.05) == 53
    assert howmany.cluster_design_effect(20) == 20.0
    assert howmany.sign_test(59, 26) < 0.001
    assert howmany.detectable_loss(200, 85 / 1034) is not None


def test_runnable_examples_and_spdx_checker_succeed() -> None:
    scripts = [ROOT / "scripts" / "check_spdx.py", *sorted((ROOT / "examples").glob("*.py"))]
    assert len(scripts) >= 3
    for script in scripts:
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"{script.name} failed:\n{proc.stderr}\n{proc.stdout}"
