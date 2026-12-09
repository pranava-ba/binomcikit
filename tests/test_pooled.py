"""Pooled testing: Hepworth & Biggerstaff (2017) bias-corrected estimators, plus intervals."""

import itertools

import numpy as np
import pytest
from scipy import optimize, stats

import binomcikit as bk
from binomcikit.pooled import (
    ESTIMATORS,
    INTERVALS,
    bias,
    information,
    loglik,
    pooled_estimate,
    pooled_interval,
    score,
)


def _expected_bias_pct(n, m, p, method):
    n = np.atleast_1d(n)
    m = np.broadcast_to(np.atleast_1d(m), n.shape)
    tot = 0.0
    for xs in itertools.product(*[range(int(k) + 1) for k in n]):
        pr = 1.0
        for xi, ni, mi in zip(xs, n, m):
            pr *= stats.binom.pmf(xi, ni, 1 - (1 - p) ** mi)
        if pr < 1e-16:
            continue
        e = pooled_estimate(list(xs), n, m, method)
        if np.isnan(
            e
        ):  # Gart's estimator is undefined when every pool is positive; the paper uses Firth's value
            e = pooled_estimate(list(xs), n, m, "firth")
        tot += pr * e
    return (tot - p) / p * 100


def _psi(n, m):
    n, m = np.asarray(n, float), np.asarray(m, float)
    return optimize.brentq(lambda p: np.prod((1 - (1 - p) ** m) ** n) - 0.05, 1e-6, 0.9)


def test_score_is_derivative_of_loglik():
    x, n, m = np.array([3.0, 2.0]), np.array([8.0, 8.0]), np.array([20.0, 5.0])
    h = 1e-7
    num = (loglik(0.04 + h, x, n, m) - loglik(0.04 - h, x, n, m)) / (2 * h)
    assert score(0.04, x, n, m) == pytest.approx(num, rel=1e-6)


def test_brookmeyer_hiv_example():
    # 7 pools of 100 individuals, 4 positive: MLE 0.00844; relative bias at p = MLE: 243%, 0.43%, -1.81%
    mle = pooled_estimate(4, 7, 100, "mle")
    assert mle == pytest.approx(0.00844, abs=5e-6)
    assert _expected_bias_pct(7, 100, mle, "mle") == pytest.approx(243, abs=0.5)
    assert _expected_bias_pct(7, 100, mle, "burrows") == pytest.approx(0.43, abs=0.005)
    assert _expected_bias_pct(7, 100, mle, "gart") == pytest.approx(-1.81, abs=0.005)


@pytest.mark.parametrize("n,m", [([8, 8], [20, 5]), ([5, 5, 5, 6], [5, 10, 25, 50]), ([7], [100])])
def test_psi_values_in_the_paper(n, m):
    expected = {2: 0.211, 4: 0.183, 1: 0.0105}[len(n)]
    assert _psi(n, m) == pytest.approx(expected, abs=6e-4)


def test_bias_at_psi_matches_paper():
    # N : mn = 700 : 1007 (the Brookmeyer design): Firth +0.17%, Gart -2.39% at p = psi = 0.0105
    psi = _psi([7], [100])
    assert _expected_bias_pct([7], [100], psi, "firth") == pytest.approx(0.17, abs=0.01)
    assert _expected_bias_pct([7], [100], psi, "gart") == pytest.approx(-2.39, abs=0.01)
    # N : mn = 500 : 55 105 255 506: maximum absolute Gart bias 1.46% at psi
    n, m = [5, 5, 5, 6], [5, 10, 25, 50]
    assert _expected_bias_pct(n, m, _psi(n, m), "gart") == pytest.approx(-1.46, abs=0.01)


@pytest.mark.parametrize("x,n,m", [(0, 10, 5), (3, 10, 5), (10, 10, 5), (4, 7, 100), (1, 5, 1)])
def test_firth_equals_burrows_for_equal_pool_sizes(x, n, m):
    assert pooled_estimate(x, n, m, "firth") == pytest.approx(
        pooled_estimate(x, n, m, "burrows"), rel=1e-9, abs=1e-12
    )


def test_firth_solves_the_modified_score_equation_for_unequal_pools():
    x, n, m = np.array([3.0, 1.0, 2.0]), np.array([8.0, 8.0, 5.0]), np.array([20.0, 5.0, 40.0])
    p = pooled_estimate(x, n, m, "firth")
    assert score(p, x, n, m) - information(p, n, m) * bias(p, n, m) == pytest.approx(0.0, abs=1e-8)
    assert p < pooled_estimate(x, n, m, "mle")  # bias correction shrinks the MLE


def test_mle_closed_form_for_equal_pool_sizes():
    assert pooled_estimate(3, 10, 5, "mle") == pytest.approx(1 - (1 - 3 / 10) ** (1 / 5), rel=1e-9)


def test_degenerate_outcomes():
    assert pooled_estimate(0, 10, 5, "mle") == 0.0
    assert pooled_estimate(0, 10, 5, "firth") == 0.0
    assert pooled_estimate(10, 10, 5, "mle") == 1.0
    assert 0 < pooled_estimate(10, 10, 5, "firth") < 1
    assert np.isnan(pooled_estimate(10, 10, 5, "gart"))


def test_single_individual_pools_reduce_to_the_binomial():
    assert pooled_estimate(3, 10, 1, "mle") == pytest.approx(0.3, rel=1e-9)
    assert pooled_estimate(3, 10, 1, "firth") == pytest.approx(
        (3 + 0.0) / 10 + 0, abs=1e-9
    )  # a = 0 when m = 1


@pytest.mark.parametrize("method", INTERVALS)
def test_interval_contains_mle_and_is_ordered(method):
    lo, hi = pooled_interval(3, 10, 5, 0.05, method)
    assert 0 <= lo <= pooled_estimate(3, 10, 5, "mle") <= hi <= 1


def test_exact_interval_is_transformed_clopper_pearson():
    lo, hi = pooled_interval(3, 10, 5, 0.05, "exact")
    cp = bk.interval(3, 10, 0.05, "clopper-pearson")
    assert (lo, hi) == pytest.approx((1 - (1 - cp[0]) ** 0.2, 1 - (1 - cp[1]) ** 0.2))


def test_exact_interval_has_guaranteed_coverage():
    n, m, alpha = 12, 4, 0.05
    for p in np.linspace(0.005, 0.5, 40):
        pi = 1 - (1 - p) ** m
        cover = 0.0
        for x in range(n + 1):
            lo, hi = pooled_interval(x, n, m, alpha, "exact")
            if lo <= p <= hi:
                cover += stats.binom.pmf(x, n, pi)
        assert cover >= 1 - alpha - 1e-9


def test_lr_and_score_endpoints_satisfy_their_equations():
    x, n, m = np.array([3.0, 2.0]), np.array([8.0, 8.0]), np.array([20.0, 5.0])
    lo, hi = pooled_interval(x, n, m, 0.05, "lr")
    p_hat = pooled_estimate(x, n, m, "mle")
    for e in (lo, hi):
        assert 2 * (loglik(p_hat, x, n, m) - loglik(e, x, n, m)) == pytest.approx(
            stats.chi2.isf(0.05, 1), abs=1e-6
        )
    lo, hi = pooled_interval(x, n, m, 0.05, "score")
    for e in (lo, hi):
        assert score(e, x, n, m) ** 2 / information(e, n, m) == pytest.approx(1.959964**2, abs=1e-4)


def test_zero_positive_pools():
    lo, hi = pooled_interval(0, 10, 5, 0.05, "lr")
    assert lo == 0.0 and hi > 0


def test_input_validation_and_exports():
    assert bk.pooled_estimate is pooled_estimate
    with pytest.raises(ValueError):
        pooled_estimate(5, 3, 2)
    with pytest.raises(ValueError):
        pooled_estimate(1, 3, 2, "nope")
    with pytest.raises(ValueError):
        pooled_estimate([1, 1], [3, 3], [2, 5], "burrows")
    with pytest.raises(ValueError):
        pooled_interval([1, 1], [3, 3], [2, 5], 0.05, "exact")
    assert set(ESTIMATORS) == {"mle", "firth", "burrows", "gart"}


@pytest.mark.parametrize("method", ["lr", "score", "wald"])
@pytest.mark.parametrize("x", [0, 7])
def test_extreme_outcomes_do_not_crash(method, x):
    lo, hi = pooled_interval(x, 7, 100, 0.05, method)
    assert 0 <= lo <= hi <= 1
    if x == 7 and method != "wald":
        assert hi == 1.0
