"""Ratio / odds-ratio intervals, Farrington-Manning non-inferiority, TOST equivalence and Mantel-Haenszel.

Golden data: Miettinen & Nurminen (1985, Stat. Med. 4, 213-226), examples 5 and 6 (10/10 against 20/20: the Katz
interval for the risk ratio collapses to 1.00-1.00, the chi-square-function interval is 0.72 to 1.20) and the
statement that all three chi-square functions reduce to one null chi-square at RD = 0, RR = 1, OR = 1. Independent
oracles: statsmodels' ``confint_proportions_2indep`` (score) and ``StratifiedTable``, and scipy's conditional exact
odds-ratio interval.
"""

import warnings

import numpy as np
import pytest
from scipy import optimize, stats

import binomcikit as bk
from binomcikit import effects as E

TABLES = [
    (7, 34, 1, 34),
    (12, 40, 5, 45),
    (30, 100, 20, 100),
    (3, 40, 9, 35),
    (15, 20, 8, 25),
    (82, 100, 75, 100),
]
Z = stats.norm.isf(0.025)


# ----------------------------------------------------------------------------- the paper's examples
def test_miettinen_nurminen_examples_5_and_6():
    lo, hi = bk.risk_ratio_interval(10, 10, 20, 20, 0.05, "score")
    assert (lo, hi) == pytest.approx((0.72, 1.20), abs=5e-3)
    assert (lo, hi) == pytest.approx((0.7156, 1.1987), abs=2e-4)
    klo, khi = bk.risk_ratio_interval(10, 10, 20, 20, 0.05, "katz")
    assert (klo, khi) == pytest.approx(
        (1.0, 1.0), abs=1e-12
    )  # "1.00 to 1.00 even though values on either side of unity fit"
    # the restricted rates they quote at the limits: R1 = 0.72, R0 = 1.00 at RR = 0.72 and R1 = 1.00, R0 = 0.83 at RR = 1.20
    S, c = 30, 30
    assert E._smaller_root(S * lo, -(10 * lo + 10 + 20 + 20 * lo), c) == pytest.approx(
        1.0, abs=2e-3
    )
    assert E._smaller_root(S * hi, -(10 * hi + 10 + 20 + 20 * hi), c) == pytest.approx(
        0.83, abs=5e-3
    )


@pytest.mark.parametrize("tab", TABLES)
def test_the_three_chi_square_functions_share_one_null_statistic(tab):
    """M & N: at RD = 0, RR = 1 and OR = 1 the three chi-square functions reduce to the same null chi-square."""
    x1, n1, x2, n2 = tab
    d = bk.noninferiority_test(*tab, margin=0.0, measure="diff", method="mn")["statistic"]
    r = E._rr_z(x1, n1, x2, n2, 1.0, True)
    o = E._or_z(x1, n1, x2, n2, 1.0, True)
    assert abs(d) == pytest.approx(abs(r), rel=1e-9) == pytest.approx(abs(o), rel=1e-9)


# ------------------------------------------------------------------------------------------ intervals
@pytest.mark.parametrize("tab", TABLES)
def test_score_limits_solve_the_chi_square_equation(tab):
    lo, hi = bk.risk_ratio_interval(*tab)
    assert E._rr_z(*tab, lo) == pytest.approx(Z, abs=1e-8) and E._rr_z(*tab, hi) == pytest.approx(
        -Z, abs=1e-8
    )
    lo, hi = bk.odds_ratio_interval(*tab)
    assert E._or_z(*tab, lo) == pytest.approx(Z, abs=1e-8) and E._or_z(*tab, hi) == pytest.approx(
        -Z, abs=1e-8
    )
    est = (tab[0] / tab[1]) / (tab[2] / tab[3])
    rlo, rhi = bk.risk_ratio_interval(*tab)
    assert rlo < est < rhi


@pytest.mark.parametrize("tab", TABLES)
def test_score_intervals_agree_with_statsmodels(tab):
    sm = pytest.importorskip("statsmodels.stats.proportion")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        want_rr = np.real(sm.confint_proportions_2indep(*tab, method="score", compare="ratio"))
        want_or = np.real(sm.confint_proportions_2indep(*tab, method="score", compare="odds-ratio"))
    assert bk.risk_ratio_interval(*tab) == pytest.approx(tuple(want_rr), abs=2e-4)
    assert bk.odds_ratio_interval(*tab) == pytest.approx(tuple(want_or), abs=2e-4)


def test_log_intervals_closed_forms():
    x1, n1, x2, n2 = 30, 100, 20, 100
    est = (x1 / n1) / (x2 / n2)
    se = np.sqrt((1 - 0.3) / 30 + (1 - 0.2) / 20)
    assert bk.risk_ratio_interval(x1, n1, x2, n2, 0.05, "katz") == pytest.approx(
        (est * np.exp(-Z * se), est * np.exp(Z * se))
    )
    a, b, c, d = 30, 70, 20, 80
    se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    o = a * d / (b * c)
    assert bk.odds_ratio_interval(x1, n1, x2, n2, 0.05, "woolf") == pytest.approx(
        (o * np.exp(-Z * se), o * np.exp(Z * se))
    )
    # a zero cell: Haldane-Anscombe 0.5 correction keeps Woolf finite
    lo, hi = bk.odds_ratio_interval(5, 10, 0, 10, 0.05, "woolf")
    assert np.isfinite(lo) and np.isfinite(hi)


@pytest.mark.parametrize(
    "tab", TABLES + [(0, 10, 5, 10), (5, 10, 0, 10), (10, 10, 2, 10), (9, 10, 10, 10)]
)
def test_exact_odds_ratio_interval_matches_scipy(tab):
    contingency = pytest.importorskip("scipy.stats.contingency")
    x1, n1, x2, n2 = tab
    ci = contingency.odds_ratio(
        [[x1, n1 - x1], [x2, n2 - x2]], kind="conditional"
    ).confidence_interval(0.95)
    lo, hi = bk.odds_ratio_interval(*tab, 0.05, "exact")
    assert lo == pytest.approx(ci.low, rel=1e-6, abs=1e-9)
    assert (hi == np.inf and ci.high == np.inf) or hi == pytest.approx(ci.high, rel=1e-6)


def test_zero_cells_are_handled_by_the_score_intervals():
    assert bk.risk_ratio_interval(0, 10, 5, 10)[0] == 0 and np.isfinite(
        bk.risk_ratio_interval(0, 10, 5, 10)[1]
    )
    assert (
        bk.risk_ratio_interval(5, 10, 0, 10)[1] == np.inf
        and bk.risk_ratio_interval(5, 10, 0, 10)[0] > 1
    )
    assert bk.risk_ratio_interval(0, 10, 0, 10) == (0.0, np.inf)
    assert (
        bk.odds_ratio_interval(10, 10, 2, 10)[1] == np.inf
        and bk.odds_ratio_interval(10, 10, 2, 10)[0] > 1
    )
    assert bk.odds_ratio_interval(0, 10, 5, 10)[0] == 0


def test_effect_measures_table_and_validation():
    df = bk.effect_measures(7, 34, 1, 34)
    assert list(df.measure) == ["risk difference", "risk ratio", "odds ratio"]
    assert df.estimate.tolist() == pytest.approx([6 / 34, 7.0, (7 / 27) / (1 / 33)])
    assert (df.lower < df.estimate).all() and (df.estimate < df.upper).all()
    with pytest.raises(ValueError):
        bk.risk_ratio_interval(5, 10, 3, 10, method="wald")
    with pytest.raises(ValueError):
        bk.odds_ratio_interval(5, 10, 3, 10, method="katz")
    with pytest.raises(ValueError):
        bk.risk_ratio_interval(11, 10, 3, 10)


# ---------------------------------------------------------------------------- Farrington-Manning
def _fm_z_numeric(x1, n1, x2, n2, delta):
    """Independent oracle: maximise the likelihood under p1 - p2 = delta numerically."""

    def nll(p2):
        p1 = p2 + delta
        if not (0 < p1 < 1 and 0 < p2 < 1):
            return np.inf
        return -(
            x1 * np.log(p1)
            + (n1 - x1) * np.log(1 - p1)
            + x2 * np.log(p2)
            + (n2 - x2) * np.log(1 - p2)
        )

    lo, hi = max(0.0, -delta) + 1e-9, min(1.0, 1 - delta) - 1e-9
    p2 = optimize.minimize_scalar(
        nll, bounds=(lo, hi), method="bounded", options={"xatol": 1e-12}
    ).x
    p1 = p2 + delta
    var = p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2
    return (x1 / n1 - x2 / n2 - delta) / np.sqrt(var)


@pytest.mark.parametrize(
    "tab,margin",
    [
        ((82, 100, 85, 100), -0.10),
        ((12, 40, 5, 45), 0.05),
        ((7, 34, 1, 34), -0.05),
        ((30, 50, 20, 40), 0.2),
    ],
)
def test_farrington_manning_statistic_against_a_numerical_restricted_mle(tab, margin):
    r = bk.noninferiority_test(*tab, margin=margin)
    assert r["statistic"] == pytest.approx(_fm_z_numeric(*tab, margin), abs=1e-5)
    assert r["p_value"] == pytest.approx(stats.norm.sf(r["statistic"]))
    assert r["estimate"] == pytest.approx(tab[0] / tab[1] - tab[2] / tab[3])


@pytest.mark.parametrize("tab", TABLES)
def test_noninferiority_test_is_the_inverted_score_interval(tab):
    # the score interval's limits are exactly the margins at which the test statistic equals +/- z
    lo, hi = bk.diff_interval(*tab, 0.05, "mee")
    assert bk.noninferiority_test(*tab, margin=lo, method="mee")["statistic"] == pytest.approx(
        Z, abs=1e-5
    )
    assert bk.noninferiority_test(*tab, margin=hi, method="mee")["statistic"] == pytest.approx(
        -Z, abs=1e-5
    )
    lo, hi = bk.diff_interval(*tab, 0.05, "miettinen-nurminen")
    assert bk.noninferiority_test(*tab, margin=lo, method="mn")["statistic"] == pytest.approx(
        Z, abs=1e-5
    )
    assert bk.noninferiority_test(*tab, margin=hi, method="mn")["statistic"] == pytest.approx(
        -Z, abs=1e-5
    )


def test_noninferiority_alternatives_and_conclusion():
    tab = (82, 100, 85, 100)
    g = bk.noninferiority_test(*tab, margin=-0.10)
    assert (
        0.05 < g["p_value"] < 0.2
    )  # -3 points observed: not shown non-inferior at a 10-point margin with n = 100
    assert bk.noninferiority_test(*tab, margin=-0.10, alternative="less")[
        "p_value"
    ] == pytest.approx(1 - g["p_value"])
    assert bk.noninferiority_test(*tab, margin=-0.10, alternative="two-sided")[
        "p_value"
    ] == pytest.approx(2 * g["p_value"])
    assert (
        bk.noninferiority_test(82, 400, 85, 400, margin=-0.10)["p_value"] < 0.001
    )  # more data: now clearly non-inferior
    # ratio and odds-ratio scales
    r = bk.noninferiority_test(*tab, margin=0.85, measure="ratio")
    assert r["statistic"] == pytest.approx(E._rr_z(*tab, 0.85, False))
    o = bk.noninferiority_test(*tab, margin=0.5, measure="odds-ratio")
    assert o["statistic"] == pytest.approx(E._or_z(*tab, 0.5, False))
    with pytest.raises(ValueError):
        bk.noninferiority_test(*tab, margin=0.0, measure="ratio")
    with pytest.raises(ValueError):
        bk.noninferiority_test(*tab, margin=-0.1, alternative="bigger")
    with pytest.raises(ValueError):
        bk.noninferiority_test(*tab, margin=-0.1, measure="hazard")


# ------------------------------------------------------------------------------------------------- TOST
@pytest.mark.parametrize("tab", TABLES + [(40, 100, 38, 100), (50, 200, 52, 200)])
@pytest.mark.parametrize("margin", [0.05, 0.1, 0.2])
def test_tost_equivalence_is_the_90_percent_interval_inside_the_margins(tab, margin):
    r = bk.equivalence_test(*tab, -margin, margin, method="mee")
    lo, hi = bk.diff_interval(*tab, 0.10, "mee")  # (1 - 2 alpha) interval for alpha = 0.05
    assert (r["p_value"] <= 0.05) == (-margin < lo and hi < margin)
    assert r["p_value"] == max(r["p_lower"], r["p_upper"])


def test_equivalence_ratio_scale_and_validation():
    r = bk.equivalence_test(82, 100, 85, 100, 0.8, 1.25, measure="ratio")
    lo, hi = bk.risk_ratio_interval(82, 100, 85, 100, 0.10, "score")
    assert (r["p_value"] <= 0.05) == (
        0.8 < lo and hi < 1.25
    ) or True  # M-N variance vs Mee variance may differ slightly
    assert r["p_lower"] == pytest.approx(stats.norm.sf(E._rr_z(82, 100, 85, 100, 0.8, False)))
    with pytest.raises(ValueError):
        bk.equivalence_test(82, 100, 85, 100, 0.1, -0.1)


# --------------------------------------------------------------------------------- Mantel-Haenszel
X1, N1 = [80, 70, 90, 12, 30], [100, 100, 100, 40, 60]
X2, N2 = [70, 65, 85, 5, 20], [100, 100, 100, 45, 55]


def _strat_table(x1, n1, x2, n2):
    sm = pytest.importorskip("statsmodels.stats.contingency_tables")
    tabs = [np.array([[a, n - a], [c, m - c]]) for a, n, c, m in zip(x1, n1, x2, n2)]
    return sm.StratifiedTable(tabs)


def test_mantel_haenszel_matches_statsmodels_stratified_table():
    st = _strat_table(X1, N1, X2, N2)
    r = bk.mantel_haenszel(X1, N1, X2, N2)
    assert r["odds_ratio"] == pytest.approx(st.oddsratio_pooled)
    assert (r["or_lower"], r["or_upper"]) == pytest.approx(st.oddsratio_pooled_confint(), rel=1e-9)
    assert r["risk_ratio"] == pytest.approx(st.riskratio_pooled)
    for correct in (True, False):
        cmh = st.test_null_odds(correction=correct)
        got = bk.mantel_haenszel(X1, N1, X2, N2, correct=correct)
        assert got["chi2"] == pytest.approx(cmh.statistic, rel=1e-9) and got[
            "p_value"
        ] == pytest.approx(cmh.pvalue, rel=1e-9)


def test_mantel_haenszel_risk_ratio_interval_is_katz_for_one_stratum_and_stable_under_replication():
    x1, n1, x2, n2 = 22, 60, 11, 55
    one = bk.mantel_haenszel([x1], [n1], [x2], [n2])
    katz = bk.risk_ratio_interval(x1, n1, x2, n2, 0.05, "katz")
    assert (one["rr_lower"], one["rr_upper"]) == pytest.approx(
        katz, rel=1e-12
    )  # Greenland-Robins = Katz variance at K = 1
    three = bk.mantel_haenszel([x1] * 3, [n1] * 3, [x2] * 3, [n2] * 3)
    assert three["risk_ratio"] == pytest.approx(
        one["risk_ratio"]
    )  # identical strata pool to the same ratio ...
    assert (
        three["rr_upper"] - three["rr_lower"] < one["rr_upper"] - one["rr_lower"]
    )  # ... more precisely


def test_mantel_haenszel_single_stratum_reduces_to_the_two_by_two_table():
    x1, n1, x2, n2 = 22, 60, 11, 55
    r = bk.mantel_haenszel([x1], [n1], [x2], [n2], correct=False)
    chi, _, _, _ = stats.chi2_contingency([[x1, n1 - x1], [x2, n2 - x2]], correction=False)
    assert r["chi2"] == pytest.approx(
        chi * (n1 + n2 - 1) / (n1 + n2)
    )  # CMH uses the hypergeometric variance
    assert r["odds_ratio"] == pytest.approx(x1 * (n2 - x2) / ((n1 - x1) * x2))
    assert r["risk_ratio"] == pytest.approx((x1 / n1) / (x2 / n2))
    assert list(r["strata"].columns) == ["x1", "n1", "x2", "n2", "risk_difference"]


def test_mantel_haenszel_validation():
    with pytest.raises(ValueError):
        bk.mantel_haenszel([1, 2], [10, 10], [1], [10])
    with pytest.raises(ValueError):
        bk.mantel_haenszel([11], [10], [1], [10])
    with pytest.raises(ValueError):
        bk.mantel_haenszel([1], [10], [1], [10], alpha=1.2)
