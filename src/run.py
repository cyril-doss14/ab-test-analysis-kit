"""Analyse the Cookie Cats gate experiment (gate at level 30 vs level 40)
and write a one-page decision memo."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .readme import put_results
from .stats import (achieved_power, bootstrap_diff_ci, cuped, peeking_false_positive_rate,
                    sample_size_per_arm, srm_pvalue, two_prop_test)

RAW = Path("data/raw/cookie_cats.csv")
OUT = Path("results")
SRM_ALERT_LEVEL = 0.01


def cuped_demo(seed=7, n=20000, true_lift=0.4):
    """CUPED needs a pre-experiment metric, which this public dataset doesn't have.
    So it is shown on a simulation with a known answer, clearly labelled as such."""
    r = np.random.default_rng(seed)
    pre = r.gamma(2.0, 10.0, 2 * n)
    arm = np.repeat([0, 1], n)
    y = 0.8 * pre + r.normal(0, 6, 2 * n) + true_lift * arm
    adj, vr = cuped(y, pre)
    se = lambda v: np.sqrt(v[arm == 0].var() / n + v[arm == 1].var() / n)
    return {"simulated": True, "true_lift": true_lift, "variance_reduction": float(vr),
            "se_raw": float(se(y)), "se_cuped": float(se(adj))}


def main(df=None, write_readme=True):
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(RAW) if df is None else df
    a, b = df[df.version == "gate_30"], df[df.version == "gate_40"]
    res = {"users": {"gate_30": len(a), "gate_40": len(b)}, "srm_p": srm_pvalue(len(a), len(b))}
    for m in ["retention_1", "retention_7"]:
        t = two_prop_test(a[m].sum(), len(a), b[m].sum(), len(b))
        res[m] = t.__dict__ | {"power_for_1pt": achieved_power(t.p_a, -0.01, min(len(a), len(b)))}
    lo, hi = bootstrap_diff_ci(a.sum_gamerounds, b.sum_gamerounds, stat=np.median)
    res["median_rounds"] = {"gate_30": float(a.sum_gamerounds.median()), "gate_40": float(b.sum_gamerounds.median()), "diff_ci": [lo, hi]}
    res["n_needed_per_arm_for_0_5pt_on_r7"] = sample_size_per_arm(res["retention_7"]["p_a"], 0.005)
    res["peeking_fpr_20_looks"] = peeking_false_positive_rate(sims=300)
    res["cuped_simulation"] = cuped_demo()
    (OUT / "metrics.json").write_text(json.dumps(res, indent=2, default=float))

    r1, r7 = res["retention_1"], res["retention_7"]
    sig7 = r7["p_value"] < 0.05
    srm_flagged = res["srm_p"] < SRM_ALERT_LEVEL
    if srm_flagged:
        decision = "Hold the rollout and investigate the allocation imbalance. Retention estimates are exploratory."
    elif sig7 and r7["diff"] > 0:
        decision = "Move the gate to level 40."
    elif sig7:
        decision = "Keep the gate at level 30."
    else:
        decision = "No clear winner. Keep the existing gate at level 30."
    memo = f"""### Decision memo: Cookie Cats gate placement

**Decision: {decision}**

**Setup.** {len(a):,} players saw the gate at level 30, {len(b):,} at level 40. Sample-ratio check p = {res['srm_p']:.3f} ({'allocation imbalance flagged' if srm_flagged else 'no imbalance flagged'} at the {SRM_ALERT_LEVEL:.0%} alert threshold).

| Metric | Gate 30 | Gate 40 | Difference (95% CI) | p-value |
|---|---:|---:|---:|---:|
| 1-day retention | {r1['p_a']:.2%} | {r1['p_b']:.2%} | {r1['diff']*100:+.2f} pts ({r1['ci_low']*100:+.2f} to {r1['ci_high']*100:+.2f}) | {r1['p_value']:.3f} |
| 7-day retention | {r7['p_a']:.2%} | {r7['p_b']:.2%} | {r7['diff']*100:+.2f} pts ({r7['ci_low']*100:+.2f} to {r7['ci_high']*100:+.2f}) | {r7['p_value']:.3f} |

Median game rounds: {res['median_rounds']['gate_30']:.0f} vs {res['median_rounds']['gate_40']:.0f} (bootstrap 95% CI of the difference {lo:+.1f} to {hi:+.1f}).

**Power.** The test had {r7['power_for_1pt']:.0%} power to detect a 1-point drop in 7-day retention. Detecting a 0.5-point change would need about {res['n_needed_per_arm_for_0_5pt_on_r7']:,} players per arm.

**Why not peek.** In a simulated A/A test checked 20 times, stopping at the first p < 0.05 "found" a winner {res['peeking_fpr_20_looks']:.0%} of the time instead of 5%.

**CUPED (simulation).** This dataset has no pre-experiment metric, so CUPED is shown on simulated data: using a pre-period covariate cut variance by {res['cuped_simulation']['variance_reduction']:.0%} and the standard error from {res['cuped_simulation']['se_raw']:.3f} to {res['cuped_simulation']['se_cuped']:.3f}.
"""
    (OUT / "MEMO.md").write_text(memo)
    if write_readme:
        put_results(memo)
    return res


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, default=float))
