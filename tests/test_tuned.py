"""Level-tuned intervals (Konietschke & Brunner 2026, Statistical Papers 67:115).

Golden data are read from the page images of the paper's Table 1 (gamma*, coverage metrics at n = 10,
alpha = 0.05) and Table 2 (every bound at n = 10). The ACD criterion has an exact root, so it is held to
the printed precision. The L2 minimiser is defined only to ~1e-3 (the risk is a step function of gamma,
their Remark 1) and the paper's optimiser stops at a nearby point with *higher* risk than ours for three of
the four families; those are checked by risk and by a tolerance, not to the last digit.
"""

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk
from binomcikit import methods as M
from binomcikit.ext import tuned as T

Z = stats.norm.isf(0.025)
FAM = {
    "wilson": "wilson-tuned",
    "agresti-coull": "agresti-coull-tuned",
    "logit": "logit-tuned",
    "clopper-pearson": "clopper-pearson-tuned",
}
# Table 1 (n = 10, 95%): gamma*  (Clopper-Pearson's is the one-sided tail probability pi)
ACD_GAMMA = {"wilson": 1.9201, "agresti-coull": 1.8125, "logit": 1.7688}
ACD_CP_PI = 0.0641
L2_GAMMA = {"wilson": 1.9361, "agresti-coull": 1.8606, "logit": 1.7719}
L2_CP_PI = 0.0526

# Table 2 (n = 10): (lower, upper) for x = 0..10
# fmt: off
T2 = {
    ("wilson", "classic"): [(0, .278), (.018, .404), (.057, .510), (.108, .603), (.168, .687), (.237, .763), (.313, .832), (.397, .892), (.490, .943), (.596, .982), (.722, 1)],
    ("wilson", "l2"): [(0, .273), (.018, .400), (.057, .506), (.109, .600), (.170, .685), (.239, .761), (.315, .830), (.400, .891), (.494, .943), (.600, .982), (.727, 1)],
    ("wilson", "acd"): [(0, .269), (.018, .397), (.058, .504), (.110, .598), (.171, .683), (.240, .760), (.317, .829), (.402, .890), (.496, .942), (.603, .982), (.731, 1)],
    ("logit", "classic"): [(0, .308), (.014, .467), (.050, .541), (.100, .624), (.158, .703), (.225, .775), (.297, .842), (.376, .900), (.459, .950), (.533, .986), (.692, 1)],
    ("logit", "l2"): [(0, .279), (.017, .418), (.058, .504), (.112, .593), (.175, .677), (.246, .754), (.323, .825), (.407, .888), (.496, .942), (.582, .983), (.721, 1)],
    ("logit", "acd"): [(0, .278), (.017, .418), (.058, .503), (.112, .592), (.175, .676), (.246, .754), (.324, .825), (.408, .888), (.497, .942), (.582, .983), (.722, 1)],
    ("agresti-coull", "classic"): [(0, .321), (0, .426), (.046, .521), (.103, .608), (.167, .688), (.237, .763), (.312, .833), (.392, .897), (.479, .954), (.574, 1), (.679, 1)],
    ("agresti-coull", "l2"): [(0, .298), (0, .407), (.050, .504), (.109, .594), (.175, .676), (.246, .754), (.324, .825), (.406, .891), (.496, .950), (.593, 1), (.702, 1)],
    ("agresti-coull", "acd"): [(0, .287), (0, .397), (.052, .496), (.112, .587), (.179, .671), (.251, .749), (.329, .821), (.413, .888), (.504, .948), (.603, 1), (.713, 1)],
    ("clopper-pearson", "classic"): [(0, .308), (.003, .445), (.025, .556), (.067, .652), (.122, .738), (.187, .813), (.262, .878), (.348, .933), (.444, .975), (.555, .997), (.692, 1)],
    ("clopper-pearson", "l2"): [(0, .255), (.005, .390), (.038, .503), (.089, .603), (.152, .693), (.225, .775), (.307, .848), (.397, .911), (.497, .962), (.610, .995), (.745, 1)],
    ("clopper-pearson", "acd"): [(0, .240), (.007, .374), (.042, .487), (.096, .588), (.162, .680), (.237, .763), (.320, .838), (.412, .904), (.513, .958), (.626, .993), (.760, 1)],
}
# fmt: on


def _grid_coverage(family, n, g, ps):
    lo, hi = T._limits(family, n, g)
    k = np.arange(n + 1)[:, None]
    pmf = stats.binom.pmf(k, n, ps[None, :])
    inside = (lo[:, None] <= ps[None, :]) & (ps[None, :] <= hi[:, None])
    return (pmf * inside).sum(0)


def _risk(family, n, g, ps):
    return float(np.mean((_grid_coverage(family, n, g, ps) - 0.95) ** 2))


@pytest.mark.parametrize("family", ["wilson", "agresti-coull", "logit"])
def test_acd_gamma_matches_table_1(family):
    assert bk.tune_gamma(10, 0.05, family, "acd") == pytest.approx(ACD_GAMMA[family], abs=2e-4)


def test_acd_clopper_pearson_tail_matches_table_1():
    g = bk.tune_gamma(10, 0.05, "clopper-pearson", "acd")
    assert stats.norm.sf(g) == pytest.approx(ACD_CP_PI, abs=5e-5)


@pytest.mark.parametrize("family", FAM)
def test_acd_tuning_makes_the_average_coverage_exactly_nominal(family):
    for n in (10, 25):
        g = bk.tune_gamma(n, 0.05, family, "acd")
        ps = (
            np.arange(200000) + 0.5
        ) / 200000  # independent grid check of the closed-form integral
        assert _grid_coverage(family, n, g, ps).mean() == pytest.approx(0.95, abs=2e-4), (family, n)


@pytest.mark.parametrize("family", ["wilson", "agresti-coull", "logit"])
def test_l2_gamma_is_near_table_1_and_not_worse_in_risk(family):
    ps = (np.arange(100000) + 0.5) / 100000
    mine = bk.tune_gamma(10, 0.05, family, "l2")
    paper = L2_GAMMA[family]
    assert mine == pytest.approx(paper, abs=8e-3)
    assert _risk(family, 10, mine, ps) <= _risk(family, 10, paper, ps) + 1e-7


def test_l2_clopper_pearson_tail_is_near_table_1_and_not_worse_in_risk():
    ps = (np.arange(100000) + 0.5) / 100000
    mine = bk.tune_gamma(10, 0.05, "clopper-pearson", "l2")
    paper = stats.norm.isf(L2_CP_PI)
    assert stats.norm.sf(mine) == pytest.approx(L2_CP_PI, abs=3e-3)
    assert _risk("clopper-pearson", 10, mine, ps) <= _risk("clopper-pearson", 10, paper, ps) + 1e-7


@pytest.mark.parametrize("family", FAM)
def test_table_2_acd_bounds(family):
    df = bk.ci(n=10, alpha=0.05, method=FAM[family], tune="acd")
    want = np.array(T2[(family, "acd")])
    np.testing.assert_allclose(df.iloc[:, 1], want[:, 0], atol=1.1e-3)
    np.testing.assert_allclose(df.iloc[:, 2], want[:, 1], atol=1.1e-3)


@pytest.mark.parametrize("family", FAM)
def test_table_2_l2_bounds_within_the_optimiser_tolerance(family):
    df = bk.ci(n=10, alpha=0.05, method=FAM[family], tune="l2")
    want = np.array(T2[(family, "l2")])
    np.testing.assert_allclose(df.iloc[:, 1], want[:, 0], atol=6e-3)
    np.testing.assert_allclose(df.iloc[:, 2], want[:, 1], atol=6e-3)


@pytest.mark.parametrize("family", FAM)
def test_table_2_classic_column_is_the_family_at_the_classical_quantile(family):
    df = bk.ci(n=10, alpha=0.05, method=FAM[family], gamma=Z)
    want = np.array(T2[(family, "classic")])
    np.testing.assert_allclose(df.iloc[:, 1], want[:, 0], atol=1.1e-3)
    np.testing.assert_allclose(df.iloc[:, 2], want[:, 1], atol=1.1e-3)


@pytest.mark.parametrize(
    "family,method",
    [
        ("wilson", "wilson"),
        ("agresti-coull", "agresti-coull"),
        ("logit", "logit"),
        ("clopper-pearson", "exact"),
    ],
)
def test_classical_quantile_reproduces_the_untuned_interval(family, method):
    n = 17
    lo, hi = bk.limits(n, 0.05, method)
    tl, th = bk.limits(n, 0.05, FAM[family], gamma=Z)
    np.testing.assert_allclose(tl, lo, atol=1e-10)
    np.testing.assert_allclose(th, hi, atol=1e-10)


def test_table_1_metrics_for_acd_wilson():
    # Table 1, Wilson, ACD row: C = 0.9500, Cmin = 0.8305, MSE*100 = 0.0500, +/- = 0.0083 / 0.0084
    g = bk.tune_gamma(10, 0.05, "wilson", "acd")
    ps = (np.arange(100000) + 0.5) / 100000
    c = _grid_coverage("wilson", 10, g, ps)
    assert c.mean() == pytest.approx(0.9500, abs=2e-4)
    assert c.min() == pytest.approx(0.8305, abs=2e-3)
    assert 100 * np.mean((c - 0.95) ** 2) == pytest.approx(0.0500, abs=6e-4)
    assert np.mean(np.maximum(c - 0.95, 0)) == pytest.approx(0.0083, abs=3e-4)
    assert np.mean(np.maximum(0.95 - c, 0)) == pytest.approx(0.0084, abs=3e-4)


def test_tuned_clopper_pearson_is_a_mid_p_like_shortening_of_exact():
    # Reiczigel (2003) via Konietschke & Brunner: tuned CP behaves like mid-P -- shorter than CP, min coverage kept
    n = 20
    cp_lo, cp_hi = bk.limits(n, 0.05, "exact")
    t_lo, t_hi = bk.limits(n, 0.05, "clopper-pearson-tuned")
    assert (t_hi - t_lo <= cp_hi - cp_lo + 1e-12).all()
    ps = np.linspace(0.01, 0.99, 197)
    cov = _grid_coverage("clopper-pearson", n, bk.tune_gamma(n, 0.05, "clopper-pearson", "acd"), ps)
    assert cov.min() > 0.90


@pytest.mark.parametrize("family", FAM)
def test_l2_risk_is_below_the_classical_interval(family):
    n, ps = 12, (np.arange(50000) + 0.5) / 50000
    assert _risk(family, n, bk.tune_gamma(n, 0.05, family, "l2"), ps) <= _risk(family, n, Z, ps)


def test_large_n_gamma_tends_to_the_classical_quantile():
    assert bk.tune_gamma(400, 0.05, "wilson", "acd") == pytest.approx(Z, abs=0.02)


def test_registry_options_and_errors():
    spec = M.lookup("wilson-tuned")
    assert spec.accepts() == {"tune", "gamma"} and spec.defaults == {"tune": "acd"}
    assert bk.tune_gamma(10, 0.05, "wilson", "mean") == bk.tune_gamma(10, 0.05, "wilson", "acd")
    with pytest.raises(ValueError):
        bk.tune_gamma(10, 0.05, "wald", "acd")
    with pytest.raises(ValueError):
        bk.tune_gamma(10, 0.05, "wilson", "sup")
    row = bk.ci(x=3, n=10, method="wilson-tuned", tune="acd")
    assert row.LWTUx[0] == pytest.approx(0.110, abs=1.1e-3)


@pytest.mark.parametrize("family", FAM)
def test_fast_cdf_coverage_equals_the_brute_force_sum(family):
    # the CDF-difference shortcut relies on limits that are non-decreasing in x
    ps = np.linspace(0.001, 0.999, 333)
    for n, g in ((7, 1.5), (30, Z), (30, 2.4)):
        np.testing.assert_allclose(
            T._coverage_on_grid(family, n, g, ps), _grid_coverage(family, n, g, ps), atol=1e-12
        )
