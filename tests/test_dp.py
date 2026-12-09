"""Differentially private binomial intervals (Kao & Reiter 2025, arXiv:2511.02227)."""

import numpy as np
import pytest
from scipy import integrate, stats

import binomcikit as bk
from binomcikit.dp import (
    METHODS,
    _laplace_cdf_tail,
    _noise_tails,
    dp_interval,
    dp_release,
)

N = 200


def test_wald_dp_formula():
    lo, hi = dp_interval(0.3, N, 0.05, "wald-dp", epsilon=0.5)
    half = 1.959964 * np.sqrt(0.3 * 0.7 / N + 2 / (N**2 * 0.25))
    assert (lo, hi) == pytest.approx((0.3 - half, 0.3 + half), abs=1e-6)


def test_wilson_dp_roots_satisfy_the_quadratic():
    z, eps, ps = 1.959964, 0.8, 0.3
    lo, hi = dp_interval(ps, N, 0.05, "wilson-dp", epsilon=eps)
    for p in (lo, hi):
        val = (N + z**2) * p**2 - (2 * N * ps + z**2) * p + N * ps**2 - 2 * z**2 / (N * eps**2)
        assert val == pytest.approx(0.0, abs=1e-6)


def test_wald_dp_is_clipped_and_often_runs_outside():
    lo, hi = dp_interval(0.1, 100, 0.05, "wald-dp", epsilon=0.1)
    assert lo == 0.0  # the unclipped lower limit is negative
    assert 0.3 < hi <= 1.0


def test_laplace_tail_matches_numerical_integration():
    rate = 7.0
    for u in (-0.4, -0.01, 0.0, 0.2, 1.0):
        num = integrate.quad(
            lambda e: 0.5 * rate * np.exp(-rate * abs(e)), u, 60.0, points=[0.0] if u < 0 else None
        )[0]
        assert float(_laplace_cdf_tail(u, rate)) == pytest.approx(num, rel=1e-7, abs=1e-12)


@pytest.mark.parametrize("method,a,b", [("bayes-uniform", 1.0, 1.0), ("bayes-jeffreys", 0.5, 0.5)])
def test_bayesian_interval_reduces_to_beta_quantiles_without_noise(method, a, b):
    lo, hi = dp_interval(0.3, N, 0.05, method, "laplace", epsilon=1e6)
    ref = stats.beta.ppf([0.025, 0.975], 60 + a, 140 + b)
    assert (lo, hi) == pytest.approx(tuple(ref), abs=1e-6)


def test_exact_interval_without_noise_is_the_mid_p_interval():
    # symmetric continuous noise puts half its mass on each side of the observed value
    lo, hi = dp_interval(0.3, N, 0.05, "exact", "laplace", epsilon=1e6)
    assert (lo, hi) == pytest.approx(bk.interval(60, N, 0.05, "mid-p"), abs=1e-9)


def test_exact_interval_with_vanishing_gaussian_noise_is_clopper_pearson():
    lo, hi = dp_interval(0.3, N, 0.05, "exact", "gaussian", sigma2=1e-4)
    assert (lo, hi) == pytest.approx(bk.interval(60, N, 0.05, "clopper-pearson"), abs=1e-9)


def test_exact_limits_sit_at_the_tail_crossing():
    obs, eps = 0.27, 0.5
    lo, hi = dp_interval(obs, N, 0.05, "exact", "laplace", epsilon=eps)
    up, low = _noise_tails(N, obs, "laplace", eps, None)
    k = np.arange(N + 1)
    assert stats.binom.pmf(k, N, lo) @ up == pytest.approx(0.025, abs=1e-9)
    assert stats.binom.pmf(k, N, hi) @ low == pytest.approx(0.025, abs=1e-9)


@pytest.mark.parametrize("method", METHODS)
def test_wider_with_stronger_privacy(method):
    a = dp_interval(0.3, N, 0.05, method, "laplace", epsilon=5.0)
    b = dp_interval(0.3, N, 0.05, method, "laplace", epsilon=0.3)
    assert (b[1] - b[0]) > (a[1] - a[0])


@pytest.mark.parametrize("method", ["bayes-uniform", "bayes-jeffreys", "exact"])
def test_limits_within_unit_interval_for_out_of_range_release(method):
    for rel in (-0.2, 0.0, 1.0, 1.3):
        lo, hi = dp_interval(rel, 50, 0.05, method, "laplace", epsilon=1.0)
        assert 0 <= lo <= hi <= 1


@pytest.mark.parametrize("mech,kw", [("laplace", {"epsilon": 1.0}), ("gaussian", {"sigma2": 2.0})])
def test_exact_interval_coverage_is_at_least_nominal(mech, kw):
    rng = np.random.default_rng(5)
    n, reps = 40, 1500
    for p in (0.15, 0.5):
        hit = 0
        for _ in range(reps):
            x = rng.binomial(n, p)
            rel = dp_release(x, n, mechanism=mech, rng=rng, **kw)
            lo, hi = dp_interval(rel, n, 0.05, "exact", mech, **kw)
            hit += lo <= p <= hi
        assert hit / reps >= 0.95 - 0.015


def test_bayesian_interval_coverage_is_near_nominal():
    rng = np.random.default_rng(8)
    n, reps, p = 60, 300, 0.4
    hit = 0
    for _ in range(reps):
        rel = dp_release(rng.binomial(n, p), n, epsilon=1.0, rng=rng)
        lo, hi = dp_interval(rel, n, 0.05, "bayes-jeffreys", epsilon=1.0, grid=1501)
        hit += lo <= p <= hi
    assert 0.90 <= hit / reps <= 0.99


def test_gaussian_mechanism_validation_and_noise():
    with pytest.raises(ValueError):
        dp_interval(0.3012, 200, 0.05, "exact", "gaussian", sigma2=2.0)  # not an integer count
    with pytest.raises(ValueError):
        dp_interval(0.3, 200, 0.05, "wald-dp", "gaussian", sigma2=2.0)
    rng = np.random.default_rng(0)
    draws = np.array(
        [dp_release(0, 1, mechanism="gaussian", sigma2=4.0, rng=rng) for _ in range(4000)]
    )
    assert draws.mean() == pytest.approx(0.0, abs=0.2) and draws.var() == pytest.approx(
        4.0, rel=0.1
    )


def test_input_validation_and_export():
    assert bk.dp_interval is dp_interval
    with pytest.raises(ValueError):
        dp_interval(0.3, 200, 0.05, "nope", epsilon=1.0)
    with pytest.raises(ValueError):
        dp_interval(0.3, 200, 0.05, "exact")  # no epsilon
    with pytest.raises(ValueError):
        dp_interval(0.3, 0, 0.05, "exact", epsilon=1.0)
