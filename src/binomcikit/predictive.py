"""Confidence intervals for the positive and negative predictive values (PPV, NPV).

Given a diagnostic test with sensitivity ``Se = x1 / n1`` (``x1`` positives among ``n1``
diseased) and specificity ``Sp = x0 / n0`` (``x0`` negatives among ``n0`` healthy) and a
known disease prevalence ``rho``,

    PPV = rho Se / (rho Se + (1 - rho)(1 - Sp)) = 1 / (1 + (1 - rho)/rho * phi_PPV),
    NPV = (1 - rho) Sp / ((1 - rho) Sp + rho (1 - Se)) = (1 - rho) / ((1 - rho) + rho * phi_NPV),

with the ratios of binomial proportions ``phi_PPV = (1 - Sp)/Se`` and ``phi_NPV = (1 - Se)/Sp``.
The *ratio* methods build an interval for ``phi`` and push its ends through these decreasing
maps; ``"delta"`` is the direct delta-method interval (Zhou's standard interval).

Methods, with how each was checked (worked example of the CIfinder R package, ``x1/n1 = 31/34``,
``x0/n0 = 32/44``, ``rho = 0.07``):

``"gart-nam"``  skewness-corrected score interval for the ratio (Gart & Nam 1988); reproduces the
                package's PPV and NPV intervals to 6 decimals.
``"fieller"``   Fieller's interval for the ratio; reproduces the package's values.
``"delta"``     delta method with ``rho`` known; reproduces the package's Zhou "standard" values
                (not clipped to [0, 1] there; clipped here).
``"mover-j"``   MOVER with equal-tailed Jeffreys intervals (Laud 2017, Donner & Zou 2012 form);
                no published numbers were available, it is tested for consistency only.
Not implemented: the package's percentile bootstrap (its worked example, 0.138 to 0.309, was not reproduced by a
plain percentile bootstrap of the two counts, 0.142 to 0.320), Walter (1975), Pepe (2003) and Zhou's
continuity-corrected interval (formulas not available from an open primary source).
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats

from ._preview import preview

METHODS = ("gart-nam", "fieller", "delta", "mover-j")


# --------------------------------------------------------------------- ratio intervals
def _scas_score(theta, x1, n1, x2, n2):
    """Gart-Nam skewness-corrected score statistic for ``H0: p1/p2 = theta`` (decreasing in theta)."""
    big_n = n1 + n2
    a = big_n * theta
    b = -(n1 * theta + x1 + n2 + x2 * theta)
    c = x1 + x2
    p2 = -c / b if a == 0 else (-b - np.sqrt(max(0.0, b * b - 4 * a * c))) / (2 * a)
    p2 = max(p2, 1e-12)
    p1 = p2 * theta
    var = max(p1 * (1 - p1) / n1 + theta**2 * p2 * (1 - p2) / n2, 1e-300)
    s1 = (x1 / n1 - theta * x2 / n2) / np.sqrt(var)
    mu3 = p1 * (1 - p1) * (1 - 2 * p1) / n1**2 - theta**3 * p2 * (1 - p2) * (1 - 2 * p2) / n2**2
    sk = mu3 / (6 * var**1.5)
    if sk == 0:
        return s1
    cc = -(s1 + sk)
    return 2 * cc / (-1 - np.sqrt(max(0.0, 1 - 4 * sk * cc)))


def _bracket_root(f, lo=1e-8, hi=1e8, steps=200):
    """Root of a decreasing function ``f`` on a geometric grid, or ``None`` if it never changes sign."""
    grid = np.geomspace(lo, hi, steps)
    vals = np.array([f(t) for t in grid])
    if vals[0] <= 0:
        return 0.0
    if vals[-1] >= 0:
        return np.inf
    i = int(np.argmax(vals < 0))
    return float(optimize.brentq(f, grid[i - 1], grid[i], xtol=1e-14, rtol=1e-13))


@preview
def ratio_interval(x1, n1, x2, n2, alpha=0.05, method="gart-nam"):
    """Interval for the ratio of two proportions ``(x1/n1) / (x2/n2)``.

    ``method`` is ``"gart-nam"`` (skewness-corrected score), ``"fieller"`` or ``"mover-j"``.
    """
    if not (0 <= x1 <= n1 and 0 <= x2 <= n2 and n1 >= 1 and n2 >= 1):
        raise ValueError("need 0 <= x <= n and n >= 1 in both groups")
    z = float(stats.norm.isf(alpha / 2))
    if x1 == 0 and x2 == 0:
        return 0.0, np.inf
    if method == "gart-nam":
        lo = _bracket_root(lambda t: _scas_score(t, x1, n1, x2, n2) - z)
        hi = _bracket_root(lambda t: _scas_score(t, x1, n1, x2, n2) + z)
        return float(lo), float(hi)
    p1, p2 = x1 / n1, x2 / n2
    if method == "fieller":
        v1, v2 = p1 * (1 - p1) / n1, p2 * (1 - p2) / n2
        a, b, c = p2**2 - z * z * v2, -2 * p1 * p2, p1**2 - z * z * v1
        d = b * b - 4 * a * c
        if a <= 0 or d < 0:
            return 0.0, np.inf
        r = sorted([(-b - np.sqrt(d)) / (2 * a), (-b + np.sqrt(d)) / (2 * a)])
        return max(r[0], 0.0), r[1]
    if method == "mover-j":
        l1, u1 = (stats.beta.ppf(q, x1 + 0.5, n1 - x1 + 0.5) for q in (alpha / 2, 1 - alpha / 2))
        l2, u2 = (stats.beta.ppf(q, x2 + 0.5, n2 - x2 + 0.5) for q in (alpha / 2, 1 - alpha / 2))
        lo = (
            p1 * p2 - np.sqrt(max(0.0, (p1 * p2) ** 2 - l1 * u2 * (2 * p1 - l1) * (2 * p2 - u2)))
        ) / (u2 * (2 * p2 - u2))
        den = l2 * (2 * p2 - l2)
        hi = (
            np.inf
            if den <= 0
            else (
                p1 * p2
                + np.sqrt(max(0.0, (p1 * p2) ** 2 - u1 * l2 * (2 * p1 - u1) * (2 * p2 - l2)))
            )
            / den
        )
        return float(lo), float(hi)
    raise ValueError("ratio method must be 'gart-nam', 'fieller' or 'mover-j'")


# ------------------------------------------------------------------- predictive values
def _ppv(se, sp, rho):
    d = rho * se + (1 - rho) * (1 - sp)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(d > 0, rho * se / d, np.nan)[()]


def _npv(se, sp, rho):
    d = (1 - rho) * sp + rho * (1 - se)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(d > 0, (1 - rho) * sp / d, np.nan)[()]


def _check(x1, n1, x0, n0, rho, alpha):
    if not (n1 >= 1 and n0 >= 1 and 0 <= x1 <= n1 and 0 <= x0 <= n0):
        raise ValueError("need 0 <= x <= n and n >= 1 for the sensitivity and specificity samples")
    if not 0 < rho < 1:
        raise ValueError("prevalence must be in (0, 1)")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")


def _delta(x1, n1, x0, n0, rho, alpha):
    se, sp = np.float64(x1 / n1), np.float64(x0 / n0)
    z = float(stats.norm.isf(alpha / 2))
    vse, vsp = se * (1 - se) / n1, sp * (1 - sp) / n0
    with np.errstate(all="ignore"):
        return _delta_values(se, sp, rho, z, vse, vsp)


def _delta_values(se, sp, rho, z, vse, vsp):
    out = {}
    d = rho * se + (1 - rho) * (1 - sp)
    est = _ppv(se, sp, rho)
    v = (
        (rho * (1 - rho) * (1 - sp) / d**2) ** 2 * vse + (rho * (1 - rho) * se / d**2) ** 2 * vsp
        if d > 0
        else np.nan
    )
    out["ppv"] = (est, est - z * np.sqrt(v), est + z * np.sqrt(v))
    e = (1 - rho) * sp + rho * (1 - se)
    est = _npv(se, sp, rho)
    v = (
        (rho * (1 - rho) * sp / e**2) ** 2 * vse + (rho * (1 - rho) * (1 - se) / e**2) ** 2 * vsp
        if e > 0
        else np.nan
    )
    out["npv"] = (est, est - z * np.sqrt(v), est + z * np.sqrt(v))
    return out


@preview
def predictive_value_interval(x1, n1, x0, n0, prevalence, alpha=0.05, method="gart-nam"):
    """Intervals for the PPV and NPV of a test.

    Parameters
    ----------
    x1, n1 : int
        Test positives among ``n1`` diseased subjects (sensitivity ``x1 / n1``).
    x0, n0 : int
        Test negatives among ``n0`` healthy subjects (specificity ``x0 / n0``).
    prevalence : float
        The known disease prevalence in the population of interest.
    method : {"gart-nam", "fieller", "delta", "mover-j"}

    Returns
    -------
    dict
        ``{"ppv": (estimate, lower, upper), "npv": (estimate, lower, upper)}``, limits in [0, 1].

    Examples
    --------
    >>> import binomcikit as bk
    >>> r = bk.predictive_value_interval(31, 34, 32, 44, 0.07)
    >>> tuple(round(v, 3) for v in r["ppv"])
    (0.201, 0.139, 0.305)
    """
    _check(x1, n1, x0, n0, prevalence, alpha)
    rho = prevalence
    se, sp = np.float64(x1 / n1), np.float64(x0 / n0)
    if method == "delta":
        raw = _delta(x1, n1, x0, n0, rho, alpha)
        return {
            k: (float(v[0]), float(np.clip(v[1], 0, 1)), float(np.clip(v[2], 0, 1)))
            for k, v in raw.items()
        }
    if method not in ("gart-nam", "fieller", "mover-j"):
        raise ValueError(f"unknown method {method!r}; choose from {METHODS}")
    odds = (1 - rho) / rho
    out = {}
    # PPV = 1 / (1 + odds * phi), phi = (1 - Sp) / Se : ratio of (n0 - x0)/n0 to x1/n1
    lo, hi = ratio_interval(n0 - x0, n0, x1, n1, alpha, method)
    out["ppv"] = (_ppv(se, sp, rho), float(1 / (1 + odds * hi)), float(1 / (1 + odds * lo)))
    # NPV = 1 / (1 + phi / odds), phi = (1 - Se) / Sp : ratio of (n1 - x1)/n1 to x0/n0
    lo, hi = ratio_interval(n1 - x1, n1, x0, n0, alpha, method)
    out["npv"] = (_npv(se, sp, rho), float(1 / (1 + hi / odds)), float(1 / (1 + lo / odds)))
    return {
        k: (float(v[0]), float(np.clip(v[1], 0, 1)), float(np.clip(v[2], 0, 1)))
        for k, v in out.items()
    }
