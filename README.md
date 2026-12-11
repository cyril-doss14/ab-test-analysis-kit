# A/B test analysis kit

A small, tested toolkit for analysing A/B tests the way a product data team does, applied to a real mobile-game experiment and finished with a one-page decision memo.

## What's in it

- **Sample-ratio mismatch check** – is the traffic split what the design said? If not, stop.
- **Two-proportion test** with confidence intervals for conversion-style metrics.
- **Power and sample size** – what the test could detect, and what it would take to detect less.
- **Bootstrap** confidence intervals for skewed metrics like game rounds played.
- **Peeking simulation** – how often an A/A test "wins" if you check it 20 times.
- **CUPED** variance reduction with a pre-experiment covariate.

## The experiment

[Cookie Cats](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing): 90,189 players were randomly given a progress gate at level 30 or level 40. Metrics: 1-day and 7-day retention, and game rounds played in the first 14 days.

The dataset has no pre-experiment metric, so CUPED is demonstrated on a clearly labelled simulation with a known true effect rather than on the real data.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
make setup
make data   # needs a Kaggle account and ~/.kaggle/kaggle.json (kaggle.com → Settings → API → Create token)
make run    # writes results/metrics.json and results/MEMO.md, and updates this README
make test
```

If you'd rather not use the Kaggle CLI, download `cookie_cats.csv` from the Kaggle page and put it in `data/raw/`.

## Results

<!-- RESULTS:START -->
### Decision memo: Cookie Cats gate placement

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

## Layout

```
src/stats.py   SRM, two-proportion test, power, CUPED, bootstrap, peeking simulation
src/run.py     analysis of the Cookie Cats test and the decision memo
tests/         unit tests with known answers
```
