"""Hypergeometric intervals (finite-population count M; capture-recapture population size N).

Golden data: Wang, Yu & Zhang (2025, J. Appl. Stat. 52, 687-701), Example 4.1 (N = 150143, n = 493, x = 355:
M in [101837, 113954], proportion [0.6782, 0.7590]) and Example 4.2 (M = 194 marked, n = 201, x = 21: N in
[1293, 2893]; the Lincoln-Petersen interval [1147, 2567] has confidence coefficient only 0.7121). Everything else
is checked by brute force over *every* integer parameter value.
"""

import os

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk


# ----------------------------------------------------------------------------------- brute force
def _icp_M(N, n, lo, hi):
    """Infimum coverage over all integer M = 0..N (closed intervals)."""
    x = np.arange(n + 1)
    ms = np.arange(N + 1)
    pmf = stats.hypergeom.pmf(x[:, None], N, ms[None, :], n)
    inside = (lo[:, None] <= ms[None, :]) & (ms[None, :] <= hi[:, None])
    return float((pmf * inside).sum(axis=0).min())


def _icp_N(M, n, lo, hi, nmax=4000):
    xm = lo.size
    x = np.arange(xm)
    ns = np.arange(max(M, n), nmax)
    pmf = stats.hypergeom.pmf(x[:, None], ns[None, :], M, n)
    inside = (lo[:, None] <= ns[None, :]) & (ns[None, :] <= hi[:, None])
    return float((pmf * inside).sum(axis=0).min())


CASES_M = [(20, 6, 0.05), (30, 9, 0.10), (41, 12, 0.05), (25, 5, 0.01)]


@pytest.mark.parametrize("N,n,alpha", CASES_M)
def test_exact_M_is_the_konijn_interval(N, n, alpha):
    lo, hi = bk.hypergeom_limits(N, n, alpha, "exact")
    a = alpha / 2
    for x in range(n + 1):
        want_lo = next(m for m in range(N + 1) if x == 0 or stats.hypergeom.sf(x - 1, N, m, n) > a)
        assert lo[x] == want_lo, (N, n, x)
        want_hi = N - next(
            m for m in range(N + 1) if (n - x) == 0 or stats.hypergeom.sf(n - x - 1, N, m, n) > a
        )
        assert hi[x] == want_hi, (N, n, x)
    assert _icp_M(N, n, lo, hi) >= 1 - alpha - 1e-12
    assert (hi == N - lo[::-1]).all()  # symmetry


@pytest.mark.parametrize("N,n,alpha", CASES_M)
def test_admissible_M_is_exact_symmetric_monotone_a_subset_and_tight(N, n, alpha):
    lo, hi = bk.hypergeom_limits(N, n, alpha, "admissible")
    elo, ehi = bk.hypergeom_limits(N, n, alpha, "exact")
    assert _icp_M(N, n, lo, hi) >= 1 - alpha - 1e-12  # exact for every integer M
    assert (hi == N - lo[::-1]).all()
    assert (np.diff(lo) >= 0).all() and (np.diff(hi) >= 0).all()
    assert (lo >= elo).all() and (hi <= ehi).all()  # a subset of the exact interval at every x
    assert (hi - lo).sum() <= (ehi - elo).sum()
    # admissible: raising any lower limit L(x) by one (which also lowers U(n - x) by symmetry) breaks exactness
    for x in range(1, n + 1):
        Ln = lo.copy()
        Ln[x] += 1
        Un = N - Ln[::-1]
        if (np.diff(Ln) < 0).any() or (Un < Ln).any():
            continue  # outside the class (not monotone)
        assert _icp_M(N, n, Ln, Un) < 1 - alpha - 1e-12, (N, n, alpha, x)


def test_hypergeom_converges_to_the_binomial_proportion_interval_for_a_huge_population():
    # sampling 40 of 10**6 is binomial sampling in all but name: M / N should be close to Clopper-Pearson's p
    N, n, x = 10**6, 40, 9
    lo, hi = bk.hypergeom_interval(x, N, n, 0.05, "exact")
    cp = bk.interval(x, n, 0.05, "exact")
    assert (lo / N, hi / N) == pytest.approx(cp, abs=2e-4)


def test_hypergeom_interval_matches_the_limits_and_validates():
    lo, hi = bk.hypergeom_limits(30, 9, 0.05, "exact")
    assert bk.hypergeom_interval(4, 30, 9, 0.05, "exact") == (int(lo[4]), int(hi[4]))
    assert bk.hypergeom_interval(4, 30, 9, 0.05, "konijn") == (int(lo[4]), int(hi[4]))
    with pytest.raises(ValueError):
        bk.hypergeom_limits(10, 11)  # n > N
    with pytest.raises(ValueError):
        bk.hypergeom_interval(12, 30, 9)  # x > n
    with pytest.raises(ValueError):
        bk.hypergeom_limits(30, 9, 0.05, "wald")
    with pytest.raises(ValueError):
        bk.hypergeom_limits(30, 9, 0.7, "admissible")


@pytest.mark.skipif(not os.environ.get("BINOMCIKIT_SLOW"), reason="~15 s; set BINOMCIKIT_SLOW=1")
def test_wang_et_al_2025_example_4_1_iso_9001_survey():
    assert bk.hypergeom_interval(355, 150143, 493, 0.05) == (101837, 113954)
    lo, hi = bk.hypergeom_interval(355, 150143, 493, 0.05)
    assert (lo / 150143, hi / 150143) == pytest.approx((0.6782, 0.7590), abs=1.1e-4)


# ------------------------------------------------------------------------------- capture-recapture
CASES_N = [(5, 6, 0.05), (4, 9, 0.10), (7, 5, 0.05)]


@pytest.mark.parametrize("M,n,alpha", CASES_N)
def test_exact_N_is_the_konijn_interval(M, n, alpha):
    lo, hi = bk.hypergeom_N_limits(M, n, alpha, "exact")
    a, nmin = alpha / 2, max(M, n)
    assert np.isinf(hi[0]) and (np.diff(lo) <= 0).all()
    for x in range(lo.size):
        ns = np.arange(nmin, 4000)
        want_lo = ns[np.argmax(stats.hypergeom.cdf(x, ns, M, n) > a)]
        assert lo[x] == want_lo, (M, n, x)
        if x > 0:
            ok = stats.hypergeom.sf(x - 1, ns, M, n) > a
            assert hi[x] == ns[np.nonzero(ok)[0].max()], (M, n, x)
    assert _icp_N(M, n, lo, hi) >= 1 - alpha - 1e-12


@pytest.mark.parametrize("M,n,alpha", CASES_N)
def test_admissible_N_is_exact_non_increasing_a_subset_and_tight(M, n, alpha):
    lo, hi = bk.hypergeom_N_limits(M, n, alpha, "admissible")
    elo, ehi = bk.hypergeom_N_limits(M, n, alpha, "exact")
    assert _icp_N(M, n, lo, hi) >= 1 - alpha - 1e-12
    assert (np.diff(lo) <= 0).all() and (np.diff(hi) <= 0).all()
    assert (lo >= elo).all() and (hi <= ehi).all() and np.isinf(hi[0])
    nmin = max(M, n)
    for x in range(
        lo.size
    ):  # raising L(x) or lowering finite U(x) by one breaks exactness or monotonicity
        for which in ("lo", "hi"):
            Ln, Un = lo.astype(float).copy(), hi.astype(float).copy()
            if which == "lo":
                Ln[x] += 1
            elif np.isfinite(Un[x]):
                Un[x] -= 1
            else:
                continue
            if (
                (np.diff(Ln) > 0).any()
                or (np.diff(Un) > 0).any()
                or (Un < Ln).any()
                or (Ln < nmin).any()
            ):
                continue
            assert _icp_N(M, n, Ln, Un) < 1 - alpha - 1e-12, (M, n, x, which)


def test_wang_et_al_2025_example_4_2_people_who_inject_drugs():
    lo, hi = bk.hypergeom_N_limits(194, 201, 0.05, "admissible")
    assert (int(lo[21]), int(hi[21])) == (1293, 2893)
    # the exact (Konijn-type) interval is wider on the lower side, and far from the Lincoln-Petersen interval
    elo, ehi = bk.hypergeom_N_limits(194, 201, 0.05, "exact")
    assert (int(elo[21]), int(ehi[21])) == (1284, 2893)
    assert bk.hypergeom_N_interval(21, 194, 201) == (1293, 2893)
    # Lincoln-Petersen [1147, 2567] has a much lower confidence coefficient than 0.95 (the paper: 0.7121)
    assert 1147 < lo[21] and 2567 < hi[21]


def test_capture_recapture_validation():
    with pytest.raises(ValueError):
        bk.hypergeom_N_interval(50, 10, 10)  # x > min(M, n)
    with pytest.raises(ValueError):
        bk.hypergeom_N_limits(10, 10, 0.05, "wald")
