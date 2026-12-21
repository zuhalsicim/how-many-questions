# Copyright 2026 Zuhal Karadavut
# SPDX-License-Identifier: Apache-2.0

"""Clustered benchmarks: adjusting paired evaluation sample sizes with Kish's design effect."""

from __future__ import annotations

from howmany import cluster_design_effect, questions_needed
from howmany.power import power


def main() -> None:
    differ_rate = 85 / 1034
    target_loss = 33 / 1034

    independent = questions_needed(differ_rate, target_loss, design_effect=1.0)
    moderate_deff = questions_needed(differ_rate, target_loss, design_effect=2.0)
    power_200_deff2 = power(200, differ_rate, target_loss, design_effect=2.0)

    full_cluster_deff = cluster_design_effect(20)
    full_cluster = questions_needed(differ_rate, target_loss, design_effect=full_cluster_deff)

    assert independent == 668
    assert moderate_deff == 1336
    assert round(100 * power_200_deff2, 1) == 10.6
    assert full_cluster == 13360

    print(f"Independent plan (DEFF = 1.0):   {independent:,} questions")
    print(
        f"Moderate clustering (DEFF = 2):  {moderate_deff:,} questions (200-item power: {100 * power_200_deff2:.1f}%)"
    )
    print(f"20-item schema clusters (DEFF = {full_cluster_deff:g}): {full_cluster:,} questions")


if __name__ == "__main__":
    main()
