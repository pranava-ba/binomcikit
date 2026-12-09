"""Wang's admissible exact interval (refined Clopper-Pearson).

Golden data from the page images of Wang (2014, Statist. Sinica 24: Table 1 and Table 2) and Wang, Yu &
Zhang (2025, J. Appl. Stat. 52: examples in section 3). The papers print limits to four decimals, rounded in the
direction that keeps coverage at least 1 - alpha for the *grid* they search, so entries are compared to within
1e-4 (the exact optimum lies between the printed neighbours).
"""

import os

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk
from binomcikit import methods as M
from binomcikit.ext import admissible as A

# Wang (2014), Table 1: n = 8, 95%, the interval C^I ("refined Clopper-Pearson")
T1_L = [0, 0.0063, 0.0463, 0.1111, 0.1929, 0.2892, 0.3695, 0.5000, 0.6305]
T1_U = [0.3695, 0.5000, 0.6305, 0.7108, 0.8071, 0.8889, 0.9537, 0.9937, 1]


def test_wang_2014_table_1_n8():
    lo, hi = bk.limits(8, 0.05, "admissible")
    np.testing.assert_allclose(lo, T1_L, atol=1.001e-4)
    np.testing.assert_allclose(hi, T1_U, atol=1.001e-4)


# Wang (2014), Table 2: total length sum_x (U - L) of C^I, n = 8, 20, 30 at 99 / 95 / 90 %
TOTAL_LENGTH = {
    (8, 0.01): 5.6936, (8, 0.05): 4.7084, (8, 0.10): 4.0640,
    (20, 0.01): 9.2126, (20, 0.05): 7.2420, (20, 0.10): 6.2188,
    (30, 0.01): 11.2358, (30, 0.05): 8.7738, (30, 0.10): 7.4956,
}  # fmt: skip


@pytest.mark.parametrize("n,alpha", sorted(TOTAL_LENGTH))
def test_wang_2014_table_2_total_length(n, alpha):
    lo, hi = bk.limits(n, alpha, "admissible")
    # (the printed intervals are rounded outward to 4 decimals, so theirs are marginally longer)
    assert float((hi - lo).sum()) == pytest.approx(TOTAL_LENGTH[(n, alpha)], abs=6e-3)
    assert float((hi - lo).sum()) <= TOTAL_LENGTH[(n, alpha)] + 1e-9


def test_wang_et_al_2025_middle_outcomes_n_1000_and_1001():
    # n = 1000: Case 1 (a single middle outcome): C^A(500) = [0.4693, 0.5307]
    L = A._squeeze(1000, 0.05, steps=1)
    assert (L[500], 1 - L[500]) == pytest.approx((0.4693, 0.5307), abs=1.001e-4)
    # n = 1001: Case 2 (two middle outcomes): C^A(500) = [0.4689, 0.5301], C^A(501) = [0.4699, 0.5311]
    L = A._squeeze(1001, 0.05, steps=1)
    assert (L[500], 1 - L[501]) == pytest.approx((0.4689, 0.5301), abs=5e-5)
    assert (L[501], 1 - L[500]) == pytest.approx((0.4699, 0.5311), abs=5e-5)


def _icp(n, lo, hi):
    """Infimum coverage by exhaustive evaluation at every left / right limit (Wang 2007) plus a fine grid."""
    x = np.arange(n + 1)
    best = 1.0
    for p in [*lo[1:][lo[1:] > 0], *hi[:-1][hi[:-1] < 1]]:
        for left in (True, False):
            m = ((lo < p) & (p <= hi)) if left else ((lo <= p) & (p < hi))
            best = min(best, float((stats.binom.pmf(x, n, p) * m).sum()))
    g = np.linspace(1e-6, 1 - 1e-6, 4001)
    pm = stats.binom.pmf(x[:, None], n, g[None, :])
    cov = (pm * ((lo[:, None] <= g[None, :]) & (g[None, :] <= hi[:, None]))).sum(0)
    return min(best, float(cov.min()))


@pytest.mark.parametrize("n", [3, 8, 11, 20])
@pytest.mark.parametrize("alpha", [0.01, 0.05, 0.10])
def test_exact_symmetric_monotone_subset_of_clopper_pearson_and_tight(n, alpha):
    lo, hi = bk.limits(n, alpha, "admissible")
    cp_lo, cp_hi = bk.limits(n, alpha, "exact")
    assert _icp(n, lo, hi) >= 1 - alpha - 1e-9  # exact
    assert _icp(n, lo, hi) == pytest.approx(1 - alpha, abs=2e-9)  # ... and no slack is left
    np.testing.assert_allclose(hi, 1 - lo[::-1], atol=1e-12)  # symmetry (1.3)
    assert (np.diff(lo) >= -1e-12).all() and (np.diff(hi) >= -1e-12).all()  # monotonicity (1.2)
    assert (lo >= cp_lo - 1e-9).all() and (hi <= cp_hi + 1e-9).all()  # a subset of Clopper-Pearson
    assert (hi - lo <= cp_hi - cp_lo + 1e-9).all()


@pytest.mark.parametrize("n,alpha", [(8, 0.05), (13, 0.10), (20, 0.05)])
def test_admissible_no_limit_can_be_tightened(n, alpha):
    """Raising any one lower limit L(j) (j >= 1) by 1e-6 -- which tightens L(j), and U(n - j) by symmetry --
    must break monotonicity or exactness: the interval cannot be shortened at any outcome."""
    lo, _ = bk.limits(n, alpha, "admissible")
    for j in range(1, n + 1):  # L(0) = 0 is forced
        Ln = lo.copy()
        Ln[j] += 1e-6
        if np.any(np.diff(Ln) < -1e-15):
            continue  # not in the class (monotone, symmetric)
        assert _icp(n, Ln, 1 - Ln[::-1]) < 1 - alpha - 1e-9, (n, j)


def test_admissible_is_never_longer_than_clopper_pearson_and_is_not_blyth_still_casella():
    n = 20
    lo, hi = bk.limits(n, 0.05, "admissible")
    cp_lo, cp_hi = bk.limits(n, 0.05, "exact")
    assert (hi - lo).sum() < (cp_hi - cp_lo).sum()
    b_lo, b_hi = bk.limits(n, 0.05, "bsc")
    # both exact and admissible, but squeezed from opposite ends (Wang 2014 section 2.4): equal total length
    assert (hi - lo).sum() == pytest.approx((b_hi - b_lo).sum(), abs=2e-2)


def test_registry_aliases_cost_and_errors():
    spec = M.lookup("refined-cp")
    assert spec.key == "admissible" and spec.guarantee == "exact" and spec.max_n == 1500
    assert bk.ci(x=3, n=8, method="wang").LADMx[0] == pytest.approx(0.1111, abs=1.001e-4)
    with pytest.raises(ValueError):
        bk.ciadmissible(10, 0.6)


@pytest.mark.skipif(
    not os.environ.get("BINOMCIKIT_SLOW"), reason="~5 minutes; set BINOMCIKIT_SLOW=1"
)
def test_wang_et_al_2025_covid_heart_failure_example():
    # 230 of 2514 COVID-19 deaths in Louisiana had congestive heart failure: [0.0806, 0.1035] (rounded outward)
    lo, hi = bk.limits(2514, 0.05, "admissible")
    assert (lo[230], hi[230]) == pytest.approx((0.0806, 0.1035), abs=1.5e-4)
