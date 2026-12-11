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
_Run `make run` to fill this section with the memo generated on your machine._
<!-- RESULTS:END -->

## Layout

```
src/stats.py   SRM, two-proportion test, power, CUPED, bootstrap, peeking simulation
src/run.py     analysis of the Cookie Cats test and the decision memo
tests/         unit tests with known answers
```
