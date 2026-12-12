# Cookie Cats A/B Test Analysis

An experiment analysis that checks allocation before making a recommendation about retention.

## Key results

<!-- KEY:START -->
| Metric | Value |
|---|---:|
| Players | 90,189 |
| Sample-ratio p-value | 0.0086 |
| Gate 40 minus gate 30, day-seven retention | -0.82 pp |
<!-- KEY:END -->

![Cookie Cats retention by gate](results/retention.png)

[![GitHub Actions](https://github.com/cyril-doss14/ab-test-analysis-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/cyril-doss14/ab-test-analysis-kit/actions/workflows/ci.yml) ![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB) [![MIT licence](https://img.shields.io/badge/Licence-MIT-28704A)](LICENSE)

## Problem

Decide whether moving the game gate is supported by the experiment.

## Data

[Cookie Cats](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing) records assignment, rounds played and retention.

## Approach

Check sample-ratio mismatch (SRM), then estimate retention differences and confidence intervals. The peeking and CUPED analyses use separate simulations.

## Results

<!-- RESULTS:START -->
**Decision: Hold the rollout and investigate the allocation imbalance. Retention estimates are exploratory.**

**Setup.** 44,700 players saw the gate at level 30, 45,489 at level 40. Sample-ratio check p = 0.009 (allocation imbalance flagged at the 1% alert threshold).

| Metric | Gate 30 | Gate 40 | Difference (95% CI) | p-value |
|---|---:|---:|---:|---:|
| 1-day retention | 44.82% | 44.23% | -0.59 pts (-1.24 to +0.06) | 0.074 |
| 7-day retention | 19.02% | 18.20% | -0.82 pts (-1.33 to -0.31) | 0.002 |

Median game rounds: 17 vs 16 (bootstrap 95% CI of the difference -1.0 to +0.0).

**Power.** The test had 97% power to detect a 1-point drop in 7-day retention. Detecting a 0.5-point change would need about 97,679 players per arm.

**Why not peek.** In a simulated A/A test checked 20 times, stopping at the first p < 0.05 "found" a winner 23% of the time instead of 5%.

**CUPED (simulation).** This dataset has no pre-experiment metric, so CUPED is shown on simulated data: using a pre-period covariate cut variance by 78% and the standard error from 0.127 to 0.060.

Verified on the 90,189-player Cookie Cats dataset. Five tests passed. The peeking and CUPED figures are from simulations. The observed retention comparison is exploratory because the sample-ratio check flagged an imbalance.
<!-- RESULTS:END -->

## What I'd do next

Check the assignment and logging records before making a causal claim about retention.

## How to run

The run downloads Cookie Cats from Kaggle’s public dataset endpoint when the CSV is absent.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
make setup
make run
make test
```

Metrics and charts go to `results/`. Runs update the results in this README.

## What I learned

- I check allocation before interpreting a significant outcome.
- I report percentage-point differences alongside p-values.
- I use simulated CUPED examples when the source has no pre-experiment covariate.
