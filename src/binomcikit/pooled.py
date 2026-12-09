"""Prevalence from pooled (group) testing.

``n_i`` pools of ``m_i`` individuals are each tested as one unit; ``x_i`` of them are positive.
With individual prevalence ``p`` and an error-free test, ``x_i ~ Binomial(n_i, 1 - (1 - p)^{m_i})``.
Point estimators (Hepworth & Biggerstaff 2017, *J. Agric. Biol. Environ. Stat.* 22, 602-614):

``"mle"``     maximum likelihood; positively biased, and ``1`` when every pool is positive.
``"firth"``   Firth's bias-correcting modified score ``S(p) - I(p) b(p) = 0``; for equal pool
              sizes it is Burrows' (1987) estimator ``1 - ((n - x + a)/(n + a))^{1/m}`` with
              ``a = (m - 1)/(2m)``.
``"burrows"`` Burrows' estimator (equal pool sizes only).
``"gart"``    the MLE minus its estimated first-order bias, ``p_hat - b(p_hat)`` (Gart 1991);
              undefined when every pool is positive.

Intervals: ``"exact"`` (equal pool sizes: Clopper-Pearson on the pool-level proportion, transformed
by the monotone map ``p = 1 - (1 - pi)^{1/m}``), ``"lr"`` (profile likelihood), ``"score"`` and
``"wald"`` (Fisher information at the MLE).
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats
from scipy.special import xlog1py, xlogy

from ._preview import preview

ESTIMATORS = ("mle", "firth", "burrows", "gart")
INTERVALS = ("exact", "lr", "score", "wald")


def _pools(x, n, m):
    x, n, m = (np.atleast_1d(np.asarray(a, dtype=float)) for a in np.broadcast_arrays(x, n, m))
    if np.any(n < 1) or np.any(m < 1) or np.any(x < 0) or np.any(x > n):
        raise ValueError("need n >= 1, m >= 1 and 0 <= x <= n for every pool size")
    if np.any(x != np.round(x)) or np.any(n != np.round(n)) or np.any(m != np.round(m)):
        raise ValueError("x, n and m must be whole numbers")
    return x, n, m


def _q(p, m):
    return (1.0 - p) ** m


def score(p, x, n, m):
    """Score function ``S(p)`` of the pooled-testing log-likelihood (Hepworth & Biggerstaff eq. 2)."""
    q = _q(p, m)
    return np.float64(np.sum(m * x / (1 - q) - m * n) / (1 - p))


def information(p, n, m):
    """Fisher information ``I(p)`` (eq. 5)."""
    q = _q(p, m)
    return np.float64(np.sum(m**2 * n * (1 - p) ** (m - 2) / (1 - q)))


def bias(p, n, m):
    """First-order bias ``b(p)`` of the MLE (Hepworth 2005; eq. after 5)."""
    q = _q(p, m)
    i = information(p, n, m)
    return np.float64(np.sum(m**2 * (m - 1) * n * (1 - p) ** (m - 3) / (1 - q)) / (2 * i**2))


def loglik(p, x, n, m):
    """Pooled-testing log-likelihood, up to the binomial coefficients."""
    q = _q(p, m)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.float64(np.sum(xlogy(x, 1 - q) + xlog1py(n - x, -(1 - q))))


_GRID = np.unique(np.concatenate([np.geomspace(1e-12, 0.5, 120), 1 - np.geomspace(1e-9, 0.5, 120)]))


def _solve(f, x, n):
    """Root of ``f`` on (0, 1), bracketed on a grid dense near both ends (``f`` goes from + to -)."""
    with np.errstate(all="ignore"):
        vals = np.array([f(p) for p in _GRID])
    ok = np.isfinite(vals)
    grid, vals = _GRID[ok], vals[ok]
    if vals[0] <= 0:
        return float(grid[0])
    if vals[-1] >= 0:
        return float(grid[-1])
    k = int(np.argmax(vals <= 0))
    return float(optimize.brentq(f, grid[k - 1], grid[k], xtol=1e-15, rtol=1e-14, maxiter=500))


def _mle(x, n, m):
    if x.sum() == 0:
        return 0.0
    if np.all(x == n):
        return 1.0
    return _solve(lambda p: score(p, x, n, m), x, n)


def _firth(x, n, m):
    if x.sum() == 0:
        return 0.0
    return _solve(lambda p: score(p, x, n, m) - information(p, n, m) * bias(p, n, m), x, n)


@preview
def pooled_estimate(x, n, m, method="firth"):
    """Estimate the individual prevalence ``p`` from pooled tests.

    Parameters
    ----------
    x, n, m : int or sequences of int
        Positive pools, number of pools and pool size, one entry per distinct pool size.
    method : {"firth", "mle", "burrows", "gart"}

    Examples
    --------
    >>> import binomcikit as bk
    >>> round(bk.pooled_estimate(4, 7, 100, "mle"), 5)   # Brookmeyer's HIV example
    0.00844
    """
    x, n, m = _pools(x, n, m)
    key = str(method).lower().strip()
    if key == "mle":
        return _mle(x, n, m)
    if key == "firth":
        return _firth(x, n, m)
    if key == "burrows":
        if np.unique(m).size != 1:
            raise ValueError("the Burrows estimator needs a single pool size")
        nn, xx, mm = n.sum(), x.sum(), m[0]
        a = (mm - 1) / (2 * mm)
        return float(1 - ((nn - xx + a) / (nn + a)) ** (1 / mm))
    if key == "gart":
        if np.all(x == n):
            return float("nan")
        p = _mle(x, n, m)
        return float(p - bias(p, n, m)) if 0 < p < 1 else p
    raise ValueError(f"unknown method {method!r}; choose from {ESTIMATORS}")


@preview
def pooled_interval(x, n, m, alpha=0.05, method="lr"):
    """Two-sided ``1 - alpha`` confidence interval for the individual prevalence ``p``.

    ``method`` is ``"exact"`` (a single pool size), ``"lr"``, ``"score"`` or ``"wald"``.
    """
    x, n, m = _pools(x, n, m)
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    key = str(method).lower().strip()
    z = float(stats.norm.isf(alpha / 2))
    if key == "exact":
        if np.unique(m).size != 1:
            raise ValueError("the exact interval needs a single pool size")
        nn, xx, mm = int(n.sum()), int(x.sum()), m[0]
        lo = 0.0 if xx == 0 else stats.beta.ppf(alpha / 2, xx, nn - xx + 1)
        hi = 1.0 if xx == nn else stats.beta.ppf(1 - alpha / 2, xx + 1, nn - xx)
        return 1 - (1 - lo) ** (1 / mm), 1 - (1 - hi) ** (1 / mm)
    if key not in INTERVALS:
        raise ValueError(f"unknown method {method!r}; choose from {INTERVALS}")
    p_hat = _mle(x, n, m)
    if key == "wald":
        if not 0 < p_hat < 1:
            return p_hat, p_hat
        se = 1 / np.sqrt(information(p_hat, n, m))
        return max(0.0, p_hat - z * se), min(1.0, p_hat + z * se)
    if key == "score":

        def g(p):
            return score(p, x, n, m) ** 2 / information(p, n, m) - z * z if p < 1 else np.nan

    else:
        ll_hat = loglik(p_hat, x, n, m)
        crit = float(stats.chi2.isf(alpha, 1))

        def g(p):
            return 2 * (ll_hat - loglik(p, x, n, m)) - crit

    def first_crossing(points):
        """First point (moving away from the MLE) where ``g`` turns positive, with its predecessor."""
        prev = p_hat
        for pt in points:
            with np.errstate(all="ignore"):
                v = g(float(pt))
            if np.isfinite(v) and v > 0:
                return float(
                    optimize.brentq(g, min(prev, pt), max(prev, pt), xtol=1e-15, rtol=1e-13)
                )
            if np.isfinite(v):
                prev = float(pt)
        return None

    lo = 0.0 if p_hat <= 0 else first_crossing(_GRID[_GRID < p_hat][::-1])
    hi = 1.0 if p_hat >= 1 else first_crossing(_GRID[_GRID > p_hat])
    return (0.0 if lo is None else lo), (1.0 if hi is None else hi)
