"""Evaluation *criteria* for an interval estimator (as opposed to interval methods).

``locally_correct`` implements the criterion of Garthwaite, Moustafa & Elfadaly (2024, *Scand. J.
Statist.* 51, 220-244): an equal-tailed interval estimator is **locally correct** if, for each tail,
the coverage *averaged between every pair of consecutive coverage spikes* is at least ``1 - alpha/2``.
It is weaker than "coverage >= 1 - alpha for every theta" (which only Clopper-Pearson-type exact
intervals meet) yet, unlike "coverage is close to nominal", has a precise pass/fail definition.
The paper shows Clopper-Pearson and Mid-P (for ``alpha < 0.1``) are locally correct and Wilson is
not -- facts the test-suite reproduces with this function.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import betainc


def _g(i, n, p):
    """``G_i(p) = int_0^p P(X >= i | t) dt = p I_p(i, n-i+1) - i/(n+1) I_p(i+1, n-i+1)``."""
    return p * betainc(i, n - i + 1, p) - i / (n + 1.0) * betainc(i + 1, n - i + 1, p)


def cycle_averages(n, lower, upper):
    """Average one-sided coverage on every cycle between consecutive limits (both tails).

    Returns a tidy ``DataFrame(side, cycle, left, right, average)``; cycles of zero width are
    skipped. ``upper`` limits must be non-decreasing in ``x`` (so ``(u_{i-1}, u_i)`` is a cycle of
    ``P(X >= i | p)``), and so must ``lower`` (cycles of ``P(X <= i | p)``).
    """
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)
    rows = []
    for i in range(1, n + 1):  # upper tail: coverage P(X >= i | p) for p in (u_{i-1}, u_i]
        a, b = upper[i - 1], upper[i]
        if b - a > 1e-14:
            rows.append(("upper", i, a, b, (_g(i, n, b) - _g(i, n, a)) / (b - a)))
    for i in range(n):  # lower tail: coverage P(X <= i | p) for p in [l_i, l_{i+1})
        a, b = lower[i], lower[i + 1]
        if b - a > 1e-14:
            avg = 1.0 - (_g(i + 1, n, b) - _g(i + 1, n, a)) / (b - a)
            rows.append(("lower", i, a, b, avg))
    return pd.DataFrame(rows, columns=["side", "cycle", "left", "right", "average"])


def locally_correct(n, alpha=0.05, method="wilson", tol=1e-9, **params):
    r"""Is ``method`` a *locally correct* interval estimator at ``(n, alpha)``?

    Computes the average coverage over every cycle of each tail (exactly, by closed-form integrals --
    no simulation) and compares it with the one-sided target :math:`1-\alpha/2`.

    Parameters
    ----------
    n : int
        Number of trials.
    alpha : float
        Two-sided significance level (each tail is judged at :math:`1-\alpha/2`).
    method : str
        Any method name :func:`binomcikit.ci` accepts.
    tol : float
        Slack when comparing an average with the target.

    Returns
    -------
    dict
        ``{"locally_correct": bool, "upper_ok": bool, "lower_ok": bool, "min_average": float,
        "target": float, "cycles": DataFrame}`` -- ``cycles`` lists every cycle and its average, so
        you can see *where* an interval falls short.

    Notes
    -----
    The criterion is defined for equal-tailed intervals; non-equal-tailed methods (Sterne,
    Blyth-Still-Casella) are judged tail by tail with the same target, which they may legitimately
    miss. Limits must be monotone in ``x``; the check reports ``False`` otherwise.

    Examples
    --------
    >>> import binomcikit as bk
    >>> bk.locally_correct(20, 0.05, "exact")["locally_correct"]
    True
    >>> bk.locally_correct(20, 0.05, "wilson")["locally_correct"]
    False
    """
    from ..limits import limits

    lo, hi = limits(int(n), alpha, method, **params)
    target = 1.0 - alpha / 2.0
    monotone = bool(
        np.all(np.diff(hi) >= -1e-12) and np.all(np.diff(lo) >= -1e-12) and hi[-1] >= 1 - 1e-12
    )
    cyc = cycle_averages(int(n), lo, hi)
    upper = cyc[cyc.side == "upper"].average
    lower = cyc[cyc.side == "lower"].average
    upper_ok = bool((upper >= target - tol).all()) if len(upper) else False
    lower_ok = bool((lower >= target - tol).all()) if len(lower) else False
    return {
        "locally_correct": bool(monotone and upper_ok and lower_ok),
        "upper_ok": upper_ok,
        "lower_ok": lower_ok,
        "min_average": float(cyc.average.min()) if len(cyc) else float("nan"),
        "target": target,
        "cycles": cyc,
    }


# ----------------------------------------------------------------------------- PEW, interval score
def _prior_predictive(n, a, b):
    """``m(x) = P(X = x)`` when ``p ~ Beta(a, b)``: the beta-binomial pmf, ``x = 0..n``."""
    from scipy.stats import betabinom

    return betabinom.pmf(np.arange(n + 1), n, a, b)


def _check_prior(a, b):
    if not (a > 0 and b > 0):
        raise ValueError("'a' and 'b' have to be positive")


def _limits_for(n, alpha, method, params):
    from ..limits import limits

    return limits(int(n), alpha, method, **params)


def interval_score(lower, upper, theta, alpha=0.05):
    """The interval score of ``[lower, upper]`` for a true value ``theta`` (Gneiting & Raftery 2007).

    ``IS = (u - l) + (2 / alpha) (l - theta) 1(theta < l) + (2 / alpha) (theta - u) 1(theta > u)``:
    the width plus a penalty proportional to how far the truth lies outside. Lower is better; it
    is a proper scoring rule for central ``1 - alpha`` intervals. Vectorised.
    """
    lower, upper, theta = (np.asarray(v, dtype=float) for v in (lower, upper, theta))
    return (
        (upper - lower)
        + (2.0 / alpha) * (lower - theta) * (theta < lower)
        + (2.0 / alpha) * (theta - upper) * (theta > upper)
    )


def expected_interval_score(n, theta, alpha=0.05, method="wilson", **params):
    """Expected interval score ``EIS(theta) = sum_x P(X = x | theta) IS(l(x), u(x), theta)`` (Hofer & Held 2022)."""
    from scipy.stats import binom

    lo, hi = _limits_for(n, alpha, method, params)
    theta = np.atleast_1d(np.asarray(theta, dtype=float))
    pmf = binom.pmf(np.arange(n + 1)[:, None], n, theta[None, :])
    return (pmf * interval_score(lo[:, None], hi[:, None], theta[None, :], alpha)).sum(axis=0)


def prior_expected_width(n, alpha=0.05, method="wilson", a=1.0, b=1.0, **params):
    """Prior expected width (PEW) of an interval under a ``Beta(a, b)`` prior (Yang, Kang & Puza 2023).

    ``PEW = sum_x m(x) (u(x) - l(x))`` with ``m`` the prior predictive (beta-binomial) probability of
    ``x`` -- the expected width when the true proportion is itself drawn from the prior. It scores an
    interval by how much precision it delivers where the prior says ``p`` is likely to be; with
    ``Beta(1, 1)`` it is simply the mean width over ``x = 0..n``. Exact (no simulation).

    Parameters
    ----------
    n : int
    alpha : float, default 0.05
    method : str
        Any method :func:`binomcikit.limits` accepts.
    a, b : float
        Beta prior shape (default the uniform ``Beta(1, 1)``).

    Examples
    --------
    >>> round(prior_expected_width(20, 0.10, "exact"), 3)      # Yang et al. 2023, Table 1
    0.317
    """
    _check_prior(a, b)
    lo, hi = _limits_for(n, alpha, method, params)
    return float((_prior_predictive(int(n), a, b) * (hi - lo)).sum())


def _integrated_score(n, lower, upper, alpha, a, b):
    """``E_{theta ~ Beta(a, b)} EIS(theta)`` in closed form via incomplete-beta functions."""
    x = np.arange(n + 1)
    m = _prior_predictive(n, a, b)
    c = (x + a) / (
        n + a + b
    )  # E[theta | x] (posterior mean) -- the first moment of the weighted pmf
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)
    lo_pen = lower * betainc(x + a, n - x + b, lower) - c * betainc(x + a + 1, n - x + b, lower)
    hi_pen = c * (1 - betainc(x + a + 1, n - x + b, upper)) - upper * (
        1 - betainc(x + a, n - x + b, upper)
    )
    return float((m * ((upper - lower) + (2.0 / alpha) * (lo_pen + hi_pen))).sum())


def integrated_interval_score(n, alpha=0.05, method="wilson", weight="uniform", **params):
    """Expected interval score averaged over the true proportion (Hofer & Held 2022, section 2.3).

    ``weight="uniform"`` integrates over ``theta`` uniformly (the integrated risk for a uniform
    prior); ``weight="jeffreys"`` integrates on the variance-stabilised scale
    ``arcsin(sqrt(theta))``, which puts more weight near 0 and 1 (the integrated risk for the
    ``Beta(1/2, 1/2)`` Jeffreys prior). A ``(a, b)`` tuple weights by ``Beta(a, b)``. The value
    returned is the *average* (the paper's integral divided by its range), computed exactly.

    Lower is better. Under uniform weighting the paper finds Wilson (or a uniform-prior Bayesian
    interval) best; with weight on extreme proportions, Jeffreys.
    """
    if isinstance(weight, str):
        key = weight.lower().strip()
        if key not in ("uniform", "jeffreys"):
            raise ValueError("'weight' has to be 'uniform', 'jeffreys' or an (a, b) tuple")
        a, b = (1.0, 1.0) if key == "uniform" else (0.5, 0.5)
    else:
        a, b = (float(v) for v in weight)
    _check_prior(a, b)
    lo, hi = _limits_for(n, alpha, method, params)
    return _integrated_score(int(n), lo, hi, alpha, a, b)
