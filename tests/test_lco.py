"""Length/Coverage Optimal intervals (Schilling & Doi 2014, The American Statistician 68, 133-145).

Golden data are read from the page images / text of the paper: the n = 20, 90 % worked example (Figures 6-8),
Table 1 (n = 20: average length, minimum and mean coverage and deficit, in percent) and Table 2 (reduction in
average length of the mean-coverage-adjusted procedure), plus the n = 12 coverage comparison with Blyth-Still-
Casella and the n = 21 nesting violation.
"""

import os

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk
from binomcikit import methods as M
from binomcikit.ext import lco as Lc


def _cover_at(n, lo, hi, p):
    x = np.arange(n + 1)
    return float((stats.binom.pmf(x, n, p) * ((lo <= p) & (p <= hi))).sum())


def _inf_cov(n, lo, hi, eps=1e-9):
    """Infimum coverage: just outside every limit (where it is attained, Wang 2007) plus a dense grid."""
    pts = [*(lo[lo > 2 * eps] - eps), *(hi[hi < 1 - 2 * eps] + eps)]
    pts += list(np.linspace(1e-4, 1 - 1e-4, 4001))
    return min(_cover_at(n, lo, hi, p) for p in pts)


def _metrics(n, lo, hi, alpha, grid=100000):
    """Average length, minimum and mean coverage and deficit, as Schilling & Doi define them (percent)."""
    g = (np.arange(grid) + 0.5) / grid
    x = np.arange(n + 1)
    pm = stats.binom.pmf(x[:, None], n, g[None, :])
    cov = (pm * ((lo[:, None] <= g[None, :]) & (g[None, :] <= hi[:, None]))).sum(0)
    return np.array(
        [
            float((hi - lo).mean()),
            100 * float(cov.min()),
            100 * Lc._mean_coverage(n, lo, hi),
            100 * float(np.mean(np.maximum(1 - alpha - cov, 0))),
        ]
    )


# ----------------------------------------------------------------- the n = 20, 90 % worked example
def test_figure_7_and_8_n20_gap_repair_and_nesting():
    lo, hi = Lc._lco_limits(20, 0.90)
    # Sterne's confidence set for x = 0 is [0, 0.127) u [0.141, 0.147); LCO keeps only the first piece
    assert hi[0] == pytest.approx(0.127, abs=6e-4)
    sterne_lo, sterne_hi = bk.limits(20, 0.10, "sterne")
    assert sterne_hi[0] == pytest.approx(0.147, abs=6e-4)  # the gap-filled hull
    # ... and the second piece goes to x = 6: l6 = 0.141 at 90 %, l6* = 0.147 at 93.85 %
    assert lo[6] == pytest.approx(0.141, abs=6e-4)
    assert Lc._lco_limits(20, 0.9385)[0][6] == pytest.approx(0.147, abs=6e-4)


def test_n21_nesting_violation_with_the_paper_values():
    # section 5.3: the 95 % lower limit for x = 6 is larger than the 90 % one (nesting violated), with values
    # 0.132 and 0.130 (the paper prints the two levels the other way round; only this order is a violation)
    l90 = bk.limits(21, 0.10, "lco")[0]
    l95 = bk.limits(21, 0.05, "lco")[0]
    assert l95[6] == pytest.approx(0.132, abs=6e-4) and l90[6] == pytest.approx(0.130, abs=6e-4)
    assert l95[6] > l90[6]
    assert l95[15] < l90[15]  # ... and the equivariant counterpart for x = 15


def test_n12_blyth_still_casella_fails_nearly_twice_as_often_near_p_184():
    lo, hi = bk.limits(12, 0.10, "lco")
    blo, bhi = bk.limits(12, 0.10, "bsc")
    best = 0.0
    for p in np.linspace(0.178, 0.192, 1401):
        best = max(best, (1 - _cover_at(12, blo, bhi, p)) / (1 - _cover_at(12, lo, hi, p)))
    assert 1.8 < best < 2.0  # "nearly twice as often"


# ----------------------------------------------------------------- Tables 1 and 2
# Table 1, n = 20, percent: (average length, min coverage, mean coverage, deficit) at 90 / 95 / 99 %
TABLE1_ADJ_LCO = {
    0.10: (0.269, 85.90, 90.00, 0.93),
    0.05: (0.319, 92.91, 95.00, 0.64),
    0.01: (0.412, 98.40, 99.00, 0.14),
}
TABLE1_OTHERS = {
    "wilson": {0.10: (0.275, 79.77, 90.70, 0.78), 0.05: (0.325, 83.66, 95.30, 0.53), 0.01: (0.417, 88.84, 98.84, 0.30)},
    "midp": {0.10: (0.283, 84.11, 91.74, 0.46), 0.05: (0.335, 92.93, 96.11, 0.26), 0.01: (0.431, 98.68, 99.32, 0.04)},
    "agresti-coull": {0.10: (0.284, 86.67, 91.95, 0.36), 0.05: (0.337, 92.92, 96.18, 0.16), 0.01: (0.435, 98.08, 99.22, 0.07)},
    "wald": {0.10: (0.268, 0.00, 80.54, 9.51), 0.05: (0.316, 0.00, 84.58, 10.42), 0.01: (0.403, 0.00, 88.28, 10.72)},
}  # fmt: skip
TOL = np.array([6e-4, 0.06, 0.02, 0.02])


def _close(got, want):
    diff = np.abs(np.asarray(got) - np.asarray(want))
    assert (diff <= TOL).all(), (got, want)


@pytest.mark.parametrize("alpha", sorted(TABLE1_ADJ_LCO))
def test_table_1_adjusted_lco_n20(alpha):
    df = bk.ci(n=20, alpha=alpha, method="lco", adjust="mean")
    got = _metrics(20, df.LLCO.to_numpy(), df.ULCO.to_numpy(), alpha)
    _close(got, TABLE1_ADJ_LCO[alpha])


@pytest.mark.parametrize("method", sorted(TABLE1_OTHERS))
@pytest.mark.parametrize("alpha", [0.10, 0.05, 0.01])
def test_table_1_other_procedures_n20(method, alpha):
    """Independent of LCO: the paper's own rows for Wilson, Mid-P, adjusted Wald (Agresti-Coull) and Wald."""
    lo, hi = bk.limits(20, alpha, method)
    _close(_metrics(20, lo, hi, alpha), TABLE1_OTHERS[method][alpha])


# Table 2: reduction (%) in average length, adjusted LCO versus strict LCO
TABLE2 = {
    0.10: [14.2, 13.5, 9.1, 6.0, 4.5],
    0.05: [13.7, 10.8, 7.6, 4.7, 3.6],
    0.01: [9.6, 6.7, 6.0, 3.8, 2.8],
}
TABLE2_N = [5, 10, 20, 50, 100]


@pytest.mark.parametrize("alpha", sorted(TABLE2))
def test_table_2_length_reduction_of_the_mean_adjusted_procedure(alpha):
    ns = TABLE2_N if os.environ.get("BINOMCIKIT_SLOW") else TABLE2_N[:3]
    for n, want in zip(ns, TABLE2[alpha]):
        strict = bk.limits(n, alpha, "lco")
        adj = bk.limits(n, alpha, "lco", adjust="mean")
        red = 100 * (1 - (adj[1] - adj[0]).mean() / (strict[1] - strict[0]).mean())
        assert red == pytest.approx(want, abs=0.06), (n, alpha)


# ----------------------------------------------------------------- structure and optimality
GRID = [(n, a) for n in (1, 2, 3, 5, 8, 12, 21, 30) for a in (0.01, 0.05, 0.10)]


@pytest.mark.parametrize("n,alpha", GRID)
def test_exact_symmetric_monotone_and_gap_free(n, alpha):
    lo, hi = bk.limits(n, alpha, "lco")
    assert _inf_cov(n, lo, hi) >= 1 - alpha - 1e-6  # strict: coverage >= 1 - alpha for every p
    np.testing.assert_allclose(hi, 1 - lo[::-1], atol=1e-9)  # equivariance
    assert (np.diff(lo) >= -1e-12).all() and (np.diff(hi) >= -1e-12).all()  # monotone in x
    fixed = Lc._fixed_segments(n, 1 - alpha)
    for x in range(n + 1):  # each x's confidence set is an interval (Step 2 closed every gap)
        runs = [j for j, (_, _, l, u) in enumerate(fixed) if l <= x <= u]
        assert not runs or runs[-1] - runs[0] + 1 == len(runs), (n, alpha, x)


@pytest.mark.parametrize("n,alpha", [(5, 0.05), (12, 0.10), (21, 0.10), (30, 0.05)])
def test_length_minimising_and_never_less_covering_than_blyth_still_casella(n, alpha):
    lo, hi = bk.limits(n, alpha, "lco")
    blo, bhi = bk.limits(n, alpha, "bsc")
    assert (hi - lo).sum() <= (bhi - blo).sum() + 1e-9
    assert Lc._mean_coverage(n, lo, hi) >= Lc._mean_coverage(n, blo, bhi) - 1e-9


def test_lco_is_strictly_shorter_than_our_bsc_at_n21_alpha_10():
    lo, hi = bk.limits(21, 0.10, "lco")
    blo, bhi = bk.limits(21, 0.10, "bsc")
    assert (bhi - blo).sum() - (hi - lo).sum() == pytest.approx(0.01414, abs=1e-4)


def test_lco_equals_sterne_where_sterne_has_no_gaps_and_differs_where_it_does():
    for n, alpha in [(10, 0.05), (15, 0.01), (8, 0.10)]:
        np.testing.assert_allclose(
            bk.limits(n, alpha, "lco")[0], bk.limits(n, alpha, "sterne")[0], atol=1e-7
        )
        np.testing.assert_allclose(
            bk.limits(n, alpha, "lco")[1], bk.limits(n, alpha, "sterne")[1], atol=1e-7
        )
    slo, shi = bk.limits(20, 0.10, "sterne")  # Sterne has a gap at x = 0 here
    lo, hi = bk.limits(20, 0.10, "lco")
    assert hi[0] < shi[0] - 0.01


def test_lco_beats_the_mean_adjusted_variant_on_guarantee_not_length():
    n, alpha = 20, 0.05
    s = bk.limits(n, alpha, "lco")
    a = bk.limits(n, alpha, "lco", adjust="mean")
    assert (a[1] - a[0]).sum() < (s[1] - s[0]).sum()  # shorter ...
    assert _inf_cov(n, *a) < 1 - alpha - 0.01  # ... because it is no longer strict
    assert Lc._mean_coverage(n, *a) == pytest.approx(
        1 - alpha, abs=1e-8
    )  # mean coverage exactly nominal


def test_registry_aliases_cost_and_errors():
    spec = M.lookup("schilling-doi")
    assert spec.key == "lco" and spec.guarantee == "exact" and spec.accepts() == {"adjust"}
    assert bk.ci(x=3, n=12, method="lco").LLCOx[0] == pytest.approx(
        bk.limits(12, 0.05, "lco")[0][3]
    )
    with pytest.raises(ValueError):
        bk.cilco(10, 0.05, adjust="max")
