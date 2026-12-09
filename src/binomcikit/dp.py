"""Interval estimates for a binomial proportion released under differential privacy.

A data steward releases a noisy proportion ``p* = (x + noise) / n`` for a sample of known size
``n``.  Following Kao & Reiter (2025, arXiv:2511.02227), the intervals below turn ``p*`` into an
interval for the population probability ``p``:

``"wald-dp"``        the Wald interval with the noise variance added (eq. 8; Laplace only)
``"wilson-dp"``      the Wilson-type interval from the quadratic (9) (Laplace only)
``"bayes-uniform"``  equal-tailed posterior interval with a uniform prior on ``p`` (eqs. 10-12, 20)
``"bayes-jeffreys"`` the same with a Jeffreys Beta(1/2, 1/2) prior (eq. 16)
``"exact"``          Clopper-Pearson-style interval: the ``p`` for which ``p*`` is an ``alpha/2``
                     tail of the noisy sampling distribution (Sec. 4.2)

Mechanisms: ``"laplace"`` adds ``Lap(0, 1/(n eps))`` to the proportion (pure ``eps``-DP);
``"gaussian"`` adds discrete Gaussian noise with variance parameter ``sigma2`` to the count
(Renyi DP; Canonne, Kamath & Steinke 2022).  The released value is used unclipped for the
Bayesian and exact intervals, as in the paper.

Differences from the paper: the Bayesian posterior quantiles are computed by deterministic
quadrature rather than Gibbs sampling, and the exact interval uses the exact tail probabilities
rather than a 1000 x 5000 simulation, so results are reproducible and free of Monte Carlo error.
In the paper's eqs. (17)-(18) the words "smallest" and "largest" are the wrong way round; the
Clopper-Pearson logic it describes (limits at the alpha/2 tail crossing) is what is implemented.
The exact and Bayesian intervals under the discrete Gaussian mechanism go beyond what the
paper tabulates (it gives only the Bayesian one).
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats

from ._preview import preview

METHODS = ("wald-dp", "wilson-dp", "bayes-uniform", "bayes-jeffreys", "exact")
MECHANISMS = ("laplace", "gaussian")


@preview
def dp_release(x, n, epsilon=None, sigma2=None, mechanism="laplace", rng=None):
    """Release a noisy proportion for ``x`` successes out of ``n`` (for simulation and examples).

    ``"laplace"``: ``x/n + Lap(0, 1/(n*epsilon))``; ``"gaussian"``: ``(x + g)/n`` with ``g`` discrete
    Gaussian with variance parameter ``sigma2``.
    """
    rng = np.random.default_rng(rng)
    _check_mechanism(mechanism, epsilon, sigma2)
    if mechanism == "laplace":
        return float(x / n + rng.laplace(0.0, 1.0 / (n * epsilon)))
    return float((x + _discrete_gaussian_draw(sigma2, rng)) / n)


def _check_mechanism(mechanism, epsilon, sigma2):
    if mechanism not in MECHANISMS:
        raise ValueError(f"mechanism must be one of {MECHANISMS}")
    if mechanism == "laplace" and not (epsilon is not None and epsilon > 0):
        raise ValueError("the Laplace mechanism needs epsilon > 0")
    if mechanism == "gaussian" and not (sigma2 is not None and sigma2 > 0):
        raise ValueError("the discrete Gaussian mechanism needs sigma2 > 0")


def _dg_support(sigma2):
    half = int(np.ceil(12 * np.sqrt(sigma2))) + 2
    g = np.arange(-half, half + 1)
    w = np.exp(-(g.astype(float) ** 2) / (2 * sigma2))
    return g, w / w.sum()


def _discrete_gaussian_draw(sigma2, rng):
    g, w = _dg_support(sigma2)
    return int(rng.choice(g, p=w))


def _laplace_cdf_tail(u, scale_inv):
    """``P(eta >= u)`` for ``eta ~ Laplace(0, 1/scale_inv)``."""
    u = np.asarray(u, dtype=float)
    tail = 0.5 * np.exp(-scale_inv * np.abs(u))
    return np.where(u >= 0, tail, 1.0 - tail)


def _noise_tails(n, obs, mechanism, epsilon, sigma2):
    """Arrays over ``k = 0..n``: ``P(p* >= obs | X = k)`` and ``P(p* <= obs | X = k)``."""
    k = np.arange(n + 1)
    if mechanism == "laplace":
        rate = n * epsilon
        upper = _laplace_cdf_tail(obs - k / n, rate)
        lower = 1.0 - _laplace_cdf_tail(obs - k / n, rate)  # P(eta <= obs - k/n); continuous noise
        return upper, lower
    y = int(round(n * obs))
    g, w = _dg_support(sigma2)
    cdf = np.cumsum(w)
    d = y - k  # noise must be >= d (upper tail) or <= d (lower tail)
    idx_le = np.clip(np.searchsorted(g, d, side="right") - 1, -1, g.size - 1)
    p_le = np.where(idx_le >= 0, cdf[np.clip(idx_le, 0, None)], 0.0)
    idx_lt = np.clip(np.searchsorted(g, d, side="left") - 1, -1, g.size - 1)
    p_lt = np.where(idx_lt >= 0, cdf[np.clip(idx_lt, 0, None)], 0.0)
    return 1.0 - p_lt, p_le


def _noise_density(n, obs, mechanism, epsilon, sigma2):
    """Array over ``k = 0..n`` proportional to ``f(p* | X = k)``."""
    k = np.arange(n + 1)
    if mechanism == "laplace":
        return 0.5 * n * epsilon * np.exp(-np.abs(obs - k / n) * n * epsilon)
    y = n * obs
    return np.exp(-((y - k) ** 2) / (2 * sigma2))


def _exact(obs, n, alpha, mechanism, epsilon, sigma2):
    upper, lower = _noise_tails(n, obs, mechanism, epsilon, sigma2)

    def upper_tail(p):
        return float(stats.binom.pmf(np.arange(n + 1), n, p) @ upper)

    def lower_tail(p):
        return float(stats.binom.pmf(np.arange(n + 1), n, p) @ lower)

    half = alpha / 2
    # P_p(p* >= obs) increases in p: the lower limit is where it crosses alpha/2
    if upper_tail(0.0) > half:
        lo = 0.0
    elif upper_tail(1.0) <= half:
        lo = 1.0
    else:
        lo = float(optimize.brentq(lambda p: upper_tail(p) - half, 0.0, 1.0, xtol=1e-12))
    # P_p(p* <= obs) decreases in p: the upper limit is where it crosses alpha/2
    if lower_tail(1.0) > half:
        hi = 1.0
    elif lower_tail(0.0) <= half:
        hi = 0.0
    else:
        hi = float(optimize.brentq(lambda p: lower_tail(p) - half, 0.0, 1.0, xtol=1e-12))
    return lo, hi


def _bayes(obs, n, alpha, prior, mechanism, epsilon, sigma2, grid=20001):
    # q = sin^2(phi): the Jeffreys prior is uniform in phi and the uniform prior is 2 sin(phi) cos(phi)
    phi = (np.arange(grid) + 0.5) * (np.pi / 2) / grid
    q = np.sin(phi) ** 2
    prior_w = np.ones(grid) if prior == "jeffreys" else 2 * np.sin(phi) * np.cos(phi)
    f = _noise_density(n, obs, mechanism, epsilon, sigma2)
    lik = np.zeros(grid)
    k = np.arange(n + 1)
    step = max(1, 4_000_000 // (n + 1))
    for i in range(0, grid, step):
        lik[i : i + step] = stats.binom.pmf(k[None, :], n, q[i : i + step, None]) @ f
    post = lik * prior_w
    cdf = np.cumsum(post)
    cdf /= cdf[-1]
    edges = np.concatenate([[0.0], np.sin(phi + (np.pi / 2) / grid / 2) ** 2])
    cdf0 = np.concatenate([[0.0], cdf])
    lo, hi = np.interp([alpha / 2, 1 - alpha / 2], cdf0, edges)
    return float(lo), float(hi)


@preview
def dp_interval(
    released,
    n,
    alpha=0.05,
    method="bayes-jeffreys",
    mechanism="laplace",
    epsilon=None,
    sigma2=None,
    grid=20001,
):
    """Interval for ``p`` from a differentially private proportion.

    Parameters
    ----------
    released : float
        The released noisy proportion ``p*`` (may lie outside [0, 1]).
    n : int
        The sample size (known).
    method : {"bayes-jeffreys", "bayes-uniform", "exact", "wald-dp", "wilson-dp"}
    mechanism : {"laplace", "gaussian"}
    epsilon : float
        Privacy parameter of the Laplace mechanism.
    sigma2 : float
        Variance parameter of the discrete Gaussian noise added to the count.
    grid : int, default 20001
        Quadrature points for the Bayesian posterior.

    Returns
    -------
    tuple of float
        ``(lower, upper)`` within [0, 1] (the two ad hoc methods are clipped to [0, 1]).

    Examples
    --------
    >>> import binomcikit as bk
    >>> lo, hi = bk.dp_interval(0.3, 1000, 0.05, "bayes-uniform", "laplace", epsilon=1.0)
    >>> 0.25 < lo < hi < 0.35
    True
    """
    if n < 1 or int(n) != n:
        raise ValueError("n must be a positive integer")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    _check_mechanism(mechanism, epsilon, sigma2)
    n = int(n)
    key = str(method).lower().strip()
    if key not in METHODS:
        raise ValueError(f"unknown method {method!r}; choose from {METHODS}")
    if mechanism == "gaussian" and abs(n * released - round(n * released)) > 1e-6:
        raise ValueError("under the discrete Gaussian mechanism n * released must be an integer")
    if key in ("wald-dp", "wilson-dp"):
        if mechanism != "laplace":
            raise ValueError(f"{key} is defined for the Laplace mechanism only")
        ps = float(np.clip(released, 0.0, 1.0))
        z = float(stats.norm.isf(alpha / 2))
        if key == "wald-dp":
            half = z * np.sqrt(ps * (1 - ps) / n + 2 / (n**2 * epsilon**2))
            return max(0.0, ps - half), min(1.0, ps + half)
        a = n + z * z
        b = -(2 * n * ps + z * z)
        c = n * ps**2 - 2 * z * z / (n * epsilon**2)
        d = b * b - 4 * a * c
        if d < 0:
            return float("nan"), float("nan")
        r = np.sqrt(d)
        return max(0.0, (-b - r) / (2 * a)), min(1.0, (-b + r) / (2 * a))
    if key == "exact":
        return _exact(released, n, alpha, mechanism, epsilon, sigma2)
    return _bayes(
        released,
        n,
        alpha,
        "jeffreys" if key == "bayes-jeffreys" else "uniform",
        mechanism,
        epsilon,
        sigma2,
        grid,
    )
