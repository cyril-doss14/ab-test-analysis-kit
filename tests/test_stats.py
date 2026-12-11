import numpy as np
import pandas as pd

from src.stats import achieved_power, cuped, sample_size_per_arm, srm_pvalue, two_prop_test


def test_srm_flags_broken_split():
    assert srm_pvalue(50000, 50000) > 0.5
    assert srm_pvalue(50000, 48000) < 0.001


def test_two_prop_known_case():
    t = two_prop_test(100, 1000, 130, 1000)
    assert round(t.diff, 3) == 0.03 and t.p_value < 0.05 and t.ci_low > 0


def test_sample_size_matches_power():
    n = sample_size_per_arm(0.10, 0.01)
    assert 0.78 < achieved_power(0.10, 0.01, n) < 0.83


def test_cuped_reduces_variance():
    r = np.random.default_rng(0)
    x = r.normal(size=5000)
    y = 2 * x + r.normal(size=5000)
    adj, vr = cuped(y, x)
    assert vr > 0.7 and np.isclose(adj.mean(), y.mean())


def test_run_on_synthetic(tmp_path, monkeypatch):
    from src import run

    r = np.random.default_rng(1)
    n = 6000
    df = pd.DataFrame({"userid": range(n), "version": np.where(r.random(n) < 0.5, "gate_30", "gate_40"),
                       "sum_gamerounds": r.poisson(30, n), "retention_1": r.random(n) < 0.45,
                       "retention_7": r.random(n) < 0.19})
    monkeypatch.chdir(tmp_path)
    res = run.main(df, write_readme=False)
    assert (tmp_path / "results" / "MEMO.md").exists() and 0 <= res["srm_p"] <= 1
