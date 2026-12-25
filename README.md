# how-many-questions

[![PyPI](https://img.shields.io/pypi/v/how-many-questions.svg)](https://pypi.org/project/how-many-questions/)
[![Downloads](https://img.shields.io/pypi/dm/how-many-questions.svg)](https://pypi.org/project/how-many-questions/)
[![Python 3.12+](https://img.shields.io/pypi/pyversions/how-many-questions.svg)](https://pypi.org/project/how-many-questions/)
[![ci](https://github.com/zuhalsicim/how-many-questions/actions/workflows/ci.yml/badge.svg)](https://github.com/zuhalsicim/how-many-questions/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24711636.svg)](https://doi.org/10.5281/zenodo.24711636)

`how-many-questions` is a zero-dependency Python library and CLI that computes exact paired trinomial sign-test (exact McNemar) statistical power, required question counts, and minimum detectable accuracy drops before or after an evaluation run. It tells engineering teams whether a 100- or 200-item benchmark actually has enough statistical power to detect a regression (for example, showing that a 200-question Spider eval had only a `26.9 %` chance of detecting a real `3.2`-point 4-bit quantization loss that requires `668` questions for `80.0 %` power).

**PyPI:** [pypi.org/project/how-many-questions](https://pypi.org/project/how-many-questions/) · **Project note:** [zuhalsicimkaradavut.com/projects/how-many-questions](https://zuhalsicimkaradavut.com/projects/how-many-questions/) · **Paired benchmark:** [sql-under-compression](https://github.com/zuhalsicim/sql-under-compression) · **Author:** [Zuhal Karadavut](https://zuhalsicimkaradavut.com)

```bash
pip install how-many-questions
how-many-questions --from 59 26 1034 --questions 200
```

## What it is for

- **Sizing CI regression gates before paying for full benchmark sweeps:** Measure the pairwise disagreement rate (`--differ`) on a short pilot run, choose the largest accuracy drop a release may tolerate (`--loss`), and compute the exact sample size needed for `80 %` or `90 %` power.
- **Auditing underpowered green smoke tests:** Check the true detection probability of a fixed 100- or 200-item evaluation suite so an inconclusive run is flagged as `INSUFFICIENT_POWER` rather than mistaken for zero regression.
- **Adjusting sample counts for clustered schemas or multi-question documents:** Inflate independent plans using Kish's design effect (`--design-effect` or `--cluster-size`) when questions share database schemas (such as Spider's 20 databases) and fail together.
- **Pre-run planning paired with post-run release gates:** Uses the exact same two-sided sign test as [`release-gate`](https://github.com/zuhalsicim/release-gate) and [`invaria`](https://github.com/zuhalsicim/invaria) (`stats.sample_size_power` and `stats.paired_release_gate`).

## How it compares to existing tools

| Approach | Uses paired `(lost, gained)` structure | Exact discrete small-sample tails | Cluster / schema dependence (`DEFF`) | Runtime footprint | Typical failure mode on a 200-item eval |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fixed 100- or 200-item smoke evals** | No | No | No | None | Ships a real `3.2`-point regression `73.1 %` of the time because power is `26.9 %`. |
| **Unpaired two-proportion stderr bars** | No (ignores shared easy/hard items) | No (Gaussian) | Rarely | `scipy` / `statsmodels` | Overstates variance by ignoring item pairing, or collapses to `0` stderr near `0 %` / `100 %`. |
| **Normal-approximation McNemar formula** | Yes | No (understates discrete step thresholds) | Manual | Custom script | Underestimates the Spider `80 %` plan (`626` questions instead of exact `668`, `7 %` too small). |
| **`how-many-questions`** | **Yes (`lost`, `gained`, `ties`)** | **Yes (exact integer Pascal thresholds + `1e-18` tail bound)** | **Yes (`--design-effect`, `--cluster-size`)** | **Python stdlib only (`0` deps)** | Assumes independent items unless `--design-effect` or `--cluster-size` is supplied (see [Architecture & Honest Limits](#architecture--honest-limits)). |

## Drop into your codebase in 3 lines

```python
from howmany import paired_power, questions_needed, sign_test

assert questions_needed(differ_rate=85 / 1034, loss=33 / 1034) == 668
print(f"p={sign_test(59, 26):.5f}, power@200={100 * paired_power(200, 85 / 1034, 33 / 1034):.1f}%")
```

**Part of the `v1.2.0` verification stack:** Drop the same exact trinomial power gate directly into multi-domain Python CI pipelines via [`invaria`](https://github.com/zuhalsicim/invaria) (`v1.2.0`, checks `stats.sample_size_power` and `stats.paired_release_gate`, [0-install browser runner](https://zuhalsicimkaradavut.com/invaria/)), pair with constructive Lean 4 and zero-dependency Rust kernels in [`vericore`](https://github.com/zuhalsicim/vericore) (`v1.2.0`, [live WebAssembly kernel](https://zuhalsicimkaradavut.com/vericore/)), and inspect failure traces in [`physdeck`](https://github.com/zuhalsicim/physdeck) (`v1.2.0`, [interactive browser lab](https://zuhalsicimkaradavut.com/physdeck/)).

## Empirical motivation: the 4-bit loss 200 questions could not see

How many questions does an eval need before it can see that a new version of a model, a 4-bit copy
for example, answers worse than the old one?

It depends on two numbers: the loss to be found, and the share of questions the two versions answer
differently. With 85 of 1,034 questions answered differently (`8.2 %`) and a loss of `3.2` points, a
run needs `668` questions to see the loss with a chance of `80 %`. A run of `200` questions sees it with
a chance of `26.9 %`.

These are the numbers of a real comparison. In
[sql-under-compression](https://github.com/zuhalsicim/sql-under-compression), Qwen2.5-Coder-1.5B-Instruct
at `q4_k_m` answered 85 of the 1,034 Spider questions differently from `f16` and lost `3.2` points: 59
questions lost, 26 gained, `p = 0.00045` in the exact sign test. My first run there had 200 questions
and could not see the loss (9 lost, 5 gained, `p = 0.424`). Taking the full run's numbers as the truth,
that was the likely outcome, not bad luck.

## CLI usage (every block verified in CI)

Python 3.12 or newer, zero runtime dependencies: install from PyPI or run directly from a clone (`python -m howmany` or `python examples/01_quickstart.py`).

`--from` takes the counts of a finished run (questions lost, questions gained, questions asked) so nothing is rounded. Without `--loss`, it plans for the measured loss of that same run and prints a warning note:

```
$ python -m howmany --from 59 26 1034 --questions 200
Questions needed: 668
  for a chance of 80.0 % to see a loss of 3.2 points (33 of 1,034 questions)
  (sign test below 0.05, 85 of 1,034 questions answered differently).
At 200 questions the chance is 26.9 %.
Note: this plans for the measured loss of the same run, which tends to understate the sample size needed; pass --loss with the smallest loss that would matter.
```

To keep the unrounded differ rate from a finished run while planning for a smaller loss that would
matter, pair `--from` with `--loss`:

```
$ python -m howmany --from 59 26 1034 --loss 2.6 --questions 200
Questions needed: 1,010
  for a chance of 80.0 % to see a loss of 2.6 points
  (sign test below 0.05, 85 of 1,034 questions answered differently).
At 200 questions the chance is 17.9 %.
```

Before a run there are no counts yet, so `--differ` and `--loss` take a share in percent and a loss
in points. Rounded to one decimal, the same run gives a slightly different plan:

```
$ python -m howmany --differ 8.2 --loss 3.2 --questions 200
Questions needed: 663
  for a chance of 80.0 % to see a loss of 3.2 points
  (sign test below 0.05, 8.2 % of questions answered differently).
At 200 questions the chance is 27.1 %.
```

The smallest loss a run of a given size sees with a chance of `80 %`:

```
$ python -m howmany --differ 8.2 --questions 200
Smallest loss seen with a chance of 80.0 % at 200 questions: 5.8 points
  (sign test below 0.05, 8.2 % of questions answered differently).
```

```
$ python -m howmany --differ 8.2 --questions 1034
Smallest loss seen with a chance of 80.0 % at 1,034 questions: 2.6 points
  (sign test below 0.05, 8.2 % of questions answered differently).
```

The share of differing questions comes from a pilot run: count the questions the two versions
answer differently and divide by the questions asked. In the first 200-question pilot above that was 14 of 200 (`7 %`):

```
$ python -m howmany --differ 7 --loss 3.2
Questions needed: 571
  for a chance of 80.0 % to see a loss of 3.2 points
  (sign test below 0.05, 7 % of questions answered differently).
```

`--level` sets the level the sign test must land below (default `0.05`), `--power` the wanted chance
(default `0.8`). Questions that share a database tend to fail together, so the independent plan is too small for
them. `--cluster-size` is how many questions share one database and fail together (`DEFF = m`, growing the plan from `668` to `13,360` for `m = 20`). `--design-effect` sets the multiplier directly when intra-cluster correlation is weaker:

```
$ python -m howmany --from 59 26 1034 --cluster-size 20
Questions needed: 13,360
  for a chance of 80.0 % to see a loss of 3.2 points (33 of 1,034 questions)
  (sign test below 0.05, 85 of 1,034 questions answered differently, cluster size 20).
Note: this plans for the measured loss of the same run, which tends to understate the sample size needed; pass --loss with the smallest loss that would matter.
```

```
$ python -m howmany --from 59 26 1034 --design-effect 2 --questions 200
Questions needed: 1,336
  for a chance of 80.0 % to see a loss of 3.2 points (33 of 1,034 questions)
  (sign test below 0.05, 85 of 1,034 questions answered differently, design effect 2).
At 200 questions the chance is 10.6 %.
Note: this plans for the measured loss of the same run, which tends to understate the sample size needed; pass --loss with the smallest loss that would matter.
```

## Architecture & Honest Limits

### How the engine works

Both versions answer the same questions, so only the questions they answer differently tell them apart ("lost" went from right to wrong, "gained" from wrong to right). For a run of `n` questions, the differing count `d` is binomial with `(n, differ_rate)`, and each differing question is lost with probability `(differ_rate + loss) / (2 * differ_rate)`.

`howmany/power.py` sums exact conditional tail probabilities outward from the binomial mode, truncating only once the geometric bound on the entire remaining tail falls below `1e-18`. Critical `lost` counts per `d` are advanced in exact arbitrary-precision Python integers via Pascal's recurrence (`_LostNeeded`), avoiding off-by-one float drift near `alpha = 0.05`. Sample-size search doubles `n` until target power is met and then bisects. Full module boundaries and extension instructions live in [ARCHITECTURE.md](ARCHITECTURE.md), and design trade-offs live in [DECISIONS.md](DECISIONS.md).

The test suite verifies `power` against exhaustive `O(n^2)` trinomial outcome enumeration up to `n = 47` within `1e-12`, checks `lost_needed` against direct `sign_test` scans across five significance levels, verifies published thresholds from `sql-under-compression` and [the companion Hugging Face technical note](https://huggingface.co/blog/ZuhalSicim/4-bit-loss-200-questions-could-not-see), and runs every `$ python -m howmany` block in this README.

### Known limits

- **The two inputs are planning assumptions.** Using the loss that a run has just measured to explain that same run's p-value is circular (post-hoc power). Always pass `--loss` with the smallest accuracy drop that would matter in production.
- **Pilot differ-rate uncertainty.** A higher differ rate requires more questions for the same net loss, so conservative planning should use the upper confidence bound of a pilot's differ rate.
- **Independent items by default.** Spider's questions share 20 databases, and questions on one database tend to fail together. Pass `--cluster-size` or `--design-effect` to evaluate independent power at `floor(n / DEFF)` (Kish's design effect, matching the variance ratio in Evan Miller's [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640)). A full clustered sign test requires per-cluster `(lost, gained)` tables that do not exist prior to running the benchmark.
- **Directional loss power under a two-sided test.** The sign test is two-sided (matching `release-gate`), while `power` counts only rejections where `lost > gained`.
- **Discrete sawtooth non-monotonicity above `80 %` differ rate.** When `differ_rate >= 0.80`, `d` is nearly deterministic and discrete critical-count steps can cause small non-monotonic dips: for example, at `95 %` differing and a `73`-point loss, doubling+bisection reports `15` (`power(15) >= 0.80 > power(14)`), while `13` also reaches `0.80`. No non-monotonicity occurs below `80 %` differ rate.
- **100,000-question ceiling.** Plans requiring `n > 100,000` return `None` (`"more than 100,000"` on the CLI) so impossible searches terminate within seconds.
- **Upward CLI loss rounding.** `detectable_loss` prints rounded up to `0.1` points on the CLI so the displayed drop always achieves at least the requested power.

## Development & Verification

```bash
pip install -r requirements-dev.txt && pip install -e . --no-deps
python scripts/check_spdx.py
ruff check . && ruff format --check .
mypy
vulture
PYTHONPATH=. lint-imports
python examples/01_quickstart.py
python examples/02_clustered_benchmarks.py
pytest -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [ARCHITECTURE.md](ARCHITECTURE.md), [SECURITY.md](SECURITY.md), and [CHANGELOG.md](CHANGELOG.md). Licensed under Apache-2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)).
