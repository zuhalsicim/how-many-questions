# Copyright 2026 Zuhal Karadavut
# SPDX-License-Identifier: Apache-2.0

"""Exact paired sign-test power and sample-size planning for model and solver evaluations."""

from howmany.power import (
    LEVEL,
    LOSS_RESOLUTION,
    MOST_QUESTIONS,
    POWER,
    cluster_design_effect,
    detectable_loss,
    lost_needed,
    questions_needed,
    sign_test,
)
from howmany.power import (
    power as paired_power,
)

__all__ = [
    "LEVEL",
    "LOSS_RESOLUTION",
    "MOST_QUESTIONS",
    "POWER",
    "cluster_design_effect",
    "detectable_loss",
    "lost_needed",
    "paired_power",
    "questions_needed",
    "sign_test",
]
