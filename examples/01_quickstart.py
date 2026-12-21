# Copyright 2026 Zuhal Karadavut
# SPDX-License-Identifier: Apache-2.0

"""Quickstart: exact trinomial sign-test sample-size and power planning on paired Spider counts."""

from __future__ import annotations

from howmany import detectable_loss, questions_needed, sign_test
from howmany.power import power


def main() -> None:
    # Real paired counts from sql-under-compression (Qwen2.5-Coder-1.5B-Instruct f16 vs q4_k_m on Spider):
    # 59 questions lost, 26 gained, out of 1,034 total questions.
    lost, gained, total = 59, 26, 1034
    differ_rate = (lost + gained) / total
    loss = (lost - gained) / total

    p_val = sign_test(lost, gained)
    needed_80 = questions_needed(differ_rate, loss)
    power_at_200 = power(200, differ_rate, loss)
    min_loss_at_200 = detectable_loss(200, differ_rate)

    assert needed_80 == 668
    assert round(100 * power_at_200, 1) == 26.9
    assert min_loss_at_200 is not None

    print(f"Observed two-sided sign-test p-value: {p_val:.5f}")
    print(f"Questions needed for 80% power on a {100 * loss:.1f}-point drop: {needed_80}")
    print(f"Statistical power of a 200-question smoke eval: {100 * power_at_200:.1f}%")
    print(f"Smallest drop detectable at 80% power with 200 questions: {100 * min_loss_at_200:.2f} points")


if __name__ == "__main__":
    main()
