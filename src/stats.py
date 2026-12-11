"""The checks every A/B test needs, written out so each step can be explained."""
from dataclasses import dataclass

import numpy as np
from scipy import stats


def srm_pvalue(n_a: int, n_b: int, expected_share_a: float = 0.5) -> float:
    """Sample-ratio mismatch: chi-square test that the split matches the design.
    A p-value below 0.001 means the randomisation or logging is broken, so stop."""
    total = n_a + n_b
    exp = [total * expected_share_a, total * (1 - expected_share_a)]
    return float(stats.chisquare([n_a, n_b], exp).pvalue)


@dataclass
class PropTest:
    p_a: float
    p_b: float
    diff: float
    rel_lift: float
    ci_low: float
    ci_high: float
    z: float
    p_value: float


def two_prop_test(x_a, n_a, x_b, n_b, alpha=0.05) -> PropTest:
    p_a, p_b = x_a / n_a, x_b / n_b
    pooled = (x_a + x_b) / (n_a + n_b)
    se0 = np.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (p_b - p_a) / se0
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    se = np.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    q = stats.norm.ppf(1 - alpha / 2)
    d = p_b - p_a
    return PropTest(p_a, p_b, d, d / p_a if p_a else np.nan, d - q * se, d + q * se, float(z), float(p))


def sample_size_per_arm(p_base, mde_abs, alpha=0.05, power=0.8) -> int:
    """Users needed per arm to detect an absolute lift of `mde_abs` on a rate."""
    p2 = p_base + mde_abs
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    var = p_base * (1 - p_base) + p2 * (1 - p2)
    return int(np.ceil((za + zb) ** 2 * var / mde_abs**2))


def achieved_power(p_base, mde_abs, n_per_arm, alpha=0.05) -> float:
    p2 = p_base + mde_abs
    se = np.sqrt(p_base * (1 - p_base) / n_per_arm + p2 * (1 - p2) / n_per_arm)
    za = stats.norm.ppf(1 - alpha / 2)
    return float(stats.norm.cdf(abs(mde_abs) / se - za))


def cuped(y, x):
    """CUPED: remove the part of the metric explained by a pre-experiment covariate.
    Returns the adjusted metric and the variance reduction achieved."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    adj = y - theta * (x - x.mean())
    return adj, 1 - np.var(adj) / np.var(y)


def bootstrap_diff_ci(a, b, stat=np.mean, n=2000, seed=0, alpha=0.05):
    r = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    d = [stat(r.choice(b, len(b))) - stat(r.choice(a, len(a))) for _ in range(n)]
    return float(np.quantile(d, alpha / 2)), float(np.quantile(d, 1 - alpha / 2))


def peeking_false_positive_rate(n_per_arm=20000, looks=20, rate=0.1, sims=500, seed=0) -> float:
    """Simulate an A/A test checked `looks` times: how often does someone wrongly
    'find' a winner if they stop at the first p < 0.05?"""
    r = np.random.default_rng(seed)
    hits = 0
    checkpoints = np.linspace(n_per_arm / looks, n_per_arm, looks).astype(int)
    for _ in range(sims):
        a = r.random(n_per_arm) < rate
        b = r.random(n_per_arm) < rate
        for c in checkpoints:
            if two_prop_test(a[:c].sum(), c, b[:c].sum(), c).p_value < 0.05:
                hits += 1
                break
    return hits / sims
