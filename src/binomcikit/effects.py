"""Ratio and odds-ratio intervals, non-inferiority and equivalence tests, and stratified (Mantel-Haenszel) analysis.

For two independent samples ``x1 / n1`` (the "treatment") and ``x2 / n2`` (the "control") the risk difference
``p1 - p2`` has its own module (:mod:`binomcikit.twoprop`); this one adds the other two effect measures and the
hypothesis tests that trials need.

**Intervals** (:func:`risk_ratio_interval`, :func:`odds_ratio_interval`, :func:`effect_measures`)

* ``"katz"`` -- Katz et al.'s log interval for ``p1 / p2``;
* ``"woolf"`` -- Woolf's log interval for the odds ratio (0.5 added to every cell when one is zero);
* ``"score"`` -- Miettinen & Nurminen's (1985) chi-square functions: for a hypothesised ratio the nuisance rates
  are replaced by their maximum-likelihood estimates *restricted* to that ratio (a quadratic, their appendix I)
  and the variance carries the unbiased factor ``S / (S - 1)``. For the risk ratio this is Koopman's interval; for
  the odds ratio it is Cornfield's without the continuity correction. Unlike the log intervals it is defined at
  zero cells and is coherent with the corresponding test (at ratio 1 all three of M & N's chi-square functions
  reduce to the same null statistic);
* ``"exact"`` -- the conditional (Fisher) exact interval for the odds ratio.

**Tests** (:func:`noninferiority_test`, :func:`equivalence_test`)

Farrington & Manning (1990) test a *non-zero* null difference (or a non-unit ratio) with the score statistic whose
variance is evaluated at the maximum-likelihood estimates restricted to the null: ``z = (r1 - r2 - delta0) /
sqrt(q1 (1 - q1) / n1 + q2 (1 - q2) / n2)``. A non-inferiority test is the one-sided version; equivalence is two
such one-sided tests (TOST) at the two margins. By score-test duality the TOST p-value is at most ``alpha`` exactly
when the ``(1 - 2 alpha)`` score interval lies inside the margins.

**Stratified analysis** (:func:`mantel_haenszel`)

The Cochran-Mantel-Haenszel test of no association across strata, the Mantel-Haenszel pooled odds ratio with the
Robins-Breslow-Greenland variance and the pooled risk ratio with the Greenland-Robins variance.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import optimize, stats

from ._preview import preview
from .twoprop_exact import _restricted_mle

__all__ = [
    "risk_ratio_interval",
    "odds_ratio_interval",
    "effect_measures",
    "noninferiority_test",
    "equivalence_test",
    "mantel_haenszel",
]

_RATIO_METHODS = ("katz", "score")
_OR_METHODS = ("woolf", "score", "exact")


def _check(x1, n1, x2, n2, alpha=None):
    for name, x, n in (("x1", x1, n1), ("x2", x2, n2)):
        if int(n) != n or n <= 0:
            raise ValueError(f"'n{name[1]}' has to be a positive integer")
        if int(x) != x or x < 0 or x > n:
            raise ValueError(f"'{name}' has to be an integer between 0 and its sample size")
    if alpha is not None and not 0 < alpha < 1:
        raise ValueError("'alpha' has to be strictly between 0 and 1")
    return int(x1), int(n1), int(x2), int(n2)


# ---------------------------------------------------------------------------- score statistics
def _roots(a, b, c):
    """Both real roots of ``a x^2 + b x + c`` by the cancellation-free formula."""
    disc = max(b * b - 4 * a * c, 0.0)
    q = -0.5 * (b + (np.sqrt(disc) if b >= 0 else -np.sqrt(disc)))
    r1 = q / a if a != 0 else np.nan
    r2 = c / q if q != 0 else np.nan
    return r1, r2


def _smaller_root(a, b, c):
    """The smaller root of a quadratic with positive roots (the restricted rate of the risk-ratio score test)."""
    return float(np.nanmin(_roots(a, b, c)))


def _root_in(a, b, c, lo, hi):
    """The root of ``a x^2 + b x + c`` inside ``[lo, hi]`` (clipped to it when rounding pushes it just outside)."""
    roots = [r for r in _roots(a, b, c) if np.isfinite(r)]
    inside = [r for r in roots if lo - 1e-9 <= r <= hi + 1e-9]
    r = inside[0] if inside else min(roots, key=lambda v: min(abs(v - lo), abs(v - hi)))
    return float(min(max(r, lo), hi))


def _rr_z(x1, n1, x2, n2, rr, correction=True):
    """Signed score statistic for ``p1 / p2 = rr`` (Miettinen & Nurminen 1985, eq. 10 and appendix I)."""
    S, c = n1 + n2, x1 + x2
    a_, b_, c_ = S * rr, -(n1 * rr + x1 + n2 + x2 * rr), c
    r0 = _smaller_root(a_, b_, c_)
    r1 = rr * r0
    var = r1 * (1 - r1) / n1 + rr * rr * r0 * (1 - r0) / n2
    if correction:
        var *= S / (S - 1)
    num = x1 / n1 - rr * x2 / n2
    if var <= 1e-300:
        return 0.0 if abs(num) < 1e-12 else float(np.sign(num) * np.inf)
    return num / np.sqrt(var)


def _or_expected(x1, n1, x2, n2, odds):
    """Expected count ``a`` in the (group 1, success) cell and the restricted rates under ``OR = odds``.

    Given the margins the cells are ``(a, n1 - a, c - a, n2 - c + a)`` and ``a (n2 - c + a) = odds (n1 - a)(c - a)``, a
    quadratic ``(1 - odds) a^2 + [n2 - c + odds (n1 + c)] a - odds n1 c = 0`` (the same equation as Miettinen & Nurminen's
    appendix I, in the count rather than the control rate, which stays well conditioned for extreme odds).
    """
    c = x1 + x2
    lo, hi = max(0.0, c - n2), min(float(n1), float(c))
    if abs(odds - 1.0) < 1e-12:
        a = n1 * c / (n1 + n2)
    else:
        a = _root_in(1 - odds, n2 - c + odds * (n1 + c), -odds * n1 * c, lo, hi)
    return a, a / n1, (c - a) / n2


def _or_z(x1, n1, x2, n2, odds, correction=True):
    """Signed score statistic for ``OR = odds`` (Miettinen & Nurminen 1985, eq. 13; Cornfield without cc)."""
    S = n1 + n2
    a, r1, r0 = _or_expected(x1, n1, x2, n2, odds)
    cells = (a, n1 - a, n2 * r0, n2 - n2 * r0)
    if min(cells) <= 1e-300:
        return 0.0 if abs(x1 - a) < 1e-12 else float(np.sign(x1 - a) * np.inf)
    var = 1.0 / sum(1.0 / v for v in cells)
    if correction:
        var *= S / (S - 1)
    return (x1 - a) / np.sqrt(var)


def _solve_ratio(zfun, z):
    """``(lower, upper)`` of ``theta > 0`` where the decreasing score statistic crosses ``+z`` and ``-z``.

    A 1601-point scan of ``log theta`` over ``[-40, 40]`` brackets each crossing, which Brent's method then
    refines; a crossing that never happens puts the limit at 0 (lower) or infinity (upper).
    """
    ts = np.linspace(-40.0, 40.0, 1601)

    def g(t):
        return float(np.clip(zfun(float(np.exp(t))), -1e300, 1e300))

    vals = np.array([g(t) for t in ts])
    lower, upper = 0.0, np.inf
    above = np.nonzero(vals > z)[0]
    if above.size:
        i = int(above[-1])
        lower = (
            np.inf
            if i == ts.size - 1
            else float(np.exp(optimize.brentq(lambda t: g(t) - z, ts[i], ts[i + 1], xtol=1e-13)))
        )
    below = np.nonzero(vals < -z)[0]
    if below.size:
        j = int(below[0])
        upper = (
            0.0
            if j == 0
            else float(np.exp(optimize.brentq(lambda t: g(t) + z, ts[j - 1], ts[j], xtol=1e-13)))
        )
    return lower, upper


# ------------------------------------------------------------------------------------- intervals
@preview
def risk_ratio_interval(x1, n1, x2, n2, alpha=0.05, method="score"):
    """Confidence interval for the risk ratio ``p1 / p2``.

    Parameters
    ----------
    x1, n1, x2, n2 : int
        Successes and trials in the two groups.
    alpha : float, default 0.05
    method : {"score", "katz"}
        ``"score"`` is Miettinen & Nurminen's chi-square function (Koopman's interval; example 6 of their paper: 10/10
        against 20/20 gives 0.72 to 1.20). ``"katz"`` is the log interval, which collapses to ``(1, 1)`` there.

    Returns
    -------
    tuple of float
        ``(lower, upper)``; ``upper`` is ``inf`` when ``x2 = 0`` and ``lower`` is 0 when ``x1 = 0``.

    Examples
    --------
    >>> import binomcikit as bk
    >>> tuple(round(v, 2) for v in bk.risk_ratio_interval(10, 10, 20, 20))
    (0.72, 1.2)
    """
    x1, n1, x2, n2 = _check(x1, n1, x2, n2, alpha)
    z = float(stats.norm.isf(alpha / 2))
    key = str(method).lower().strip()
    if key not in _RATIO_METHODS:
        raise ValueError(f"'method' has to be one of {list(_RATIO_METHODS)}")
    if key == "katz":
        if x1 == 0 or x2 == 0:
            lo = 0.0 if x1 == 0 else np.nan
            return (lo, np.inf) if x2 == 0 else (0.0, np.nan)
        est = (x1 / n1) / (x2 / n2)
        se = np.sqrt((1 - x1 / n1) / x1 + (1 - x2 / n2) / x2)
        return float(est * np.exp(-z * se)), float(est * np.exp(z * se))
    if x1 == 0 and x2 == 0:
        return 0.0, np.inf
    return _solve_ratio(lambda t: _rr_z(x1, n1, x2, n2, t), z)


@preview
def odds_ratio_interval(x1, n1, x2, n2, alpha=0.05, method="score"):
    """Confidence interval for the odds ratio ``[p1 / (1 - p1)] / [p2 / (1 - p2)]``.

    Parameters
    ----------
    method : {"score", "woolf", "exact"}
        ``"score"``: Miettinen & Nurminen's chi-square function (Cornfield's interval without the continuity
        correction and with the unbiased variance). ``"woolf"``: ``exp(log OR +/- z sqrt(1/a + 1/b + 1/c + 1/d))``
        with 0.5 added to every cell when one is zero. ``"exact"``: the conditional exact (Fisher) interval from the
        non-central hypergeometric distribution.
    """
    x1, n1, x2, n2 = _check(x1, n1, x2, n2, alpha)
    z = float(stats.norm.isf(alpha / 2))
    key = str(method).lower().strip()
    if key not in _OR_METHODS:
        raise ValueError(f"'method' has to be one of {list(_OR_METHODS)}")
    a, b, c, d = x1, n1 - x1, x2, n2 - x2
    if key == "woolf":
        if min(a, b, c, d) == 0:
            a, b, c, d = (v + 0.5 for v in (a, b, c, d))
        est = np.log(a * d / (b * c))
        se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
        return float(np.exp(est - z * se)), float(np.exp(est + z * se))
    if key == "exact":
        return _exact_or(x1, n1, x2, n2, alpha)
    return _solve_ratio(lambda t: _or_z(x1, n1, x2, n2, t), z)


def _exact_or(x1, n1, x2, n2, alpha):
    """Conditional exact interval: ``P(X >= x1 | OR) = alpha / 2`` and ``P(X <= x1 | OR) = alpha / 2``."""
    total, m = n1 + n2, x1 + x2
    lo_x, hi_x = max(0, m - n2), min(n1, m)
    a = alpha / 2

    def sf(odds):  # P(X >= x1)
        return stats.nchypergeom_fisher.sf(x1 - 1, total, n1, m, odds)

    def cdf(odds):  # P(X <= x1)
        return stats.nchypergeom_fisher.cdf(x1, total, n1, m, odds)

    lower = (
        0.0
        if x1 <= lo_x
        else float(np.exp(optimize.brentq(lambda t: sf(np.exp(t)) - a, -60, 60, xtol=1e-13)))
    )
    upper = (
        np.inf
        if x1 >= hi_x
        else float(np.exp(optimize.brentq(lambda t: cdf(np.exp(t)) - a, -60, 60, xtol=1e-13)))
    )
    return lower, upper


@preview
def effect_measures(x1, n1, x2, n2, alpha=0.05):
    """Risk difference, risk ratio and odds ratio with their score intervals, as a ``DataFrame``.

    The risk difference uses Miettinen & Nurminen's interval (:func:`binomcikit.diff_interval`), the ratios their
    score intervals above.
    """
    from .twoprop import diff_interval

    x1, n1, x2, n2 = _check(x1, n1, x2, n2, alpha)
    p1, p2 = x1 / n1, x2 / n2
    with np.errstate(divide="ignore", invalid="ignore"):
        rr = p1 / p2 if p2 > 0 else np.inf
        orr = (p1 / (1 - p1)) / (p2 / (1 - p2)) if 0 < p1 < 1 and 0 < p2 < 1 else np.nan
    rows = [
        ("risk difference", p1 - p2, *diff_interval(x1, n1, x2, n2, alpha, "miettinen-nurminen")),
        ("risk ratio", rr, *risk_ratio_interval(x1, n1, x2, n2, alpha, "score")),
        ("odds ratio", orr, *odds_ratio_interval(x1, n1, x2, n2, alpha, "score")),
    ]
    return pd.DataFrame(rows, columns=["measure", "estimate", "lower", "upper"])


# ------------------------------------------------------------------------------------------- tests
_MEASURES = ("diff", "ratio", "odds-ratio")
_MEASURE_ALIASES = {
    "difference": "diff",
    "rd": "diff",
    "rr": "ratio",
    "risk-ratio": "ratio",
    "or": "odds-ratio",
}


def _measure(measure):
    key = _MEASURE_ALIASES.get(str(measure).lower().strip(), str(measure).lower().strip())
    if key not in _MEASURES:
        raise ValueError(f"'measure' has to be one of {list(_MEASURES)}")
    return key


def _null_z(x1, n1, x2, n2, theta0, measure, correction):
    """Farrington-Manning / Miettinen-Nurminen score statistic for the null value ``theta0``."""
    if measure == "diff":
        q1, q2 = _restricted_mle(x1 / n1, x2 / n2, n1, n2, theta0)
        q1, q2 = float(q1), float(q2)
        var = q1 * (1 - q1) / n1 + q2 * (1 - q2) / n2
        if correction:
            var *= (n1 + n2) / (n1 + n2 - 1)
        num = x1 / n1 - x2 / n2 - theta0
        if var <= 1e-300:
            return 0.0 if abs(num) < 1e-12 else float(np.sign(num) * np.inf)
        return num / np.sqrt(var)
    if measure == "ratio":
        if theta0 <= 0:
            raise ValueError("a ratio margin has to be positive")
        return _rr_z(x1, n1, x2, n2, theta0, correction)
    if theta0 <= 0:
        raise ValueError("an odds-ratio margin has to be positive")
    return _or_z(x1, n1, x2, n2, theta0, correction)


@preview
def noninferiority_test(
    x1, n1, x2, n2, margin, measure="diff", alternative="greater", method="mee"
):
    """Farrington-Manning score test of a non-zero null difference (or non-unit ratio).

    Tests ``H0: theta <= margin`` against ``H1: theta > margin`` (``alternative="greater"``), where ``theta`` is
    ``p1 - p2`` (``measure="diff"``), ``p1 / p2`` (``"ratio"``) or the odds ratio (``"odds-ratio"``). Non-inferiority
    of the treatment (group 1) for a success outcome uses a *negative* difference margin (``-0.10``: "at most ten
    points worse") or a ratio margin below 1 (``0.9``).

    Parameters
    ----------
    margin : float
        The null value ``theta0``.
    measure : {"diff", "ratio", "odds-ratio"}
    alternative : {"greater", "less", "two-sided"}
    method : {"mee", "mn"}
        ``"mee"``: the variance at the restricted maximum-likelihood estimates (Farrington & Manning 1990);
        ``"mn"``: the same times ``S / (S - 1)`` (Miettinen & Nurminen 1985), so that the test matches the
        ``"miettinen-nurminen"`` interval.

    Returns
    -------
    dict
        ``statistic`` (the signed z), ``p_value``, ``estimate``, ``margin``, ``alternative``.

    Examples
    --------
    >>> import binomcikit as bk
    >>> r = bk.noninferiority_test(82, 100, 85, 100, margin=-0.10)    # a 3-point deficit against a 10-point margin
    >>> round(r["statistic"], 3), round(r["p_value"], 4)
    (1.32, 0.0935)
    """
    x1, n1, x2, n2 = _check(x1, n1, x2, n2)
    meas = _measure(measure)
    corr = {"mee": False, "fm": False, "mn": True, "miettinen-nurminen": True}.get(
        str(method).lower().strip()
    )
    if corr is None:
        raise ValueError("'method' has to be 'mee' (Farrington-Manning) or 'mn'")
    z = _null_z(x1, n1, x2, n2, float(margin), meas, corr)
    alt = str(alternative).lower().replace("_", "-").replace(".", "-").strip()
    if alt in ("greater", "g"):
        p = float(stats.norm.sf(z))
    elif alt in ("less", "l"):
        p = float(stats.norm.cdf(z))
    elif alt in ("two-sided", "two", "2"):
        p = float(2 * stats.norm.sf(abs(z)))
    else:
        raise ValueError("'alternative' has to be 'greater', 'less' or 'two-sided'")
    p1, p2 = x1 / n1, x2 / n2
    est = {"diff": p1 - p2, "ratio": p1 / p2 if p2 > 0 else np.inf}.get(meas, np.nan)
    if meas == "odds-ratio":
        est = (p1 / (1 - p1)) / (p2 / (1 - p2)) if 0 < p1 < 1 and 0 < p2 < 1 else np.nan
    return {
        "statistic": float(z),
        "p_value": p,
        "estimate": float(est),
        "margin": float(margin),
        "alternative": alt,
    }


@preview
def equivalence_test(x1, n1, x2, n2, lower, upper, measure="diff", method="mee"):
    """Two one-sided tests (TOST) for equivalence within ``[lower, upper]``.

    Rejects ``H0: theta <= lower`` and ``H0: theta >= upper`` with the Farrington-Manning score statistic; equivalence is
    concluded at level ``alpha`` when the larger of the two one-sided p-values is at most ``alpha``, which for the
    score statistic is the same as the ``(1 - 2 alpha)`` interval lying inside ``(lower, upper)``.

    Returns
    -------
    dict
        ``p_value`` (the TOST p-value, the larger of the two), ``p_lower``, ``p_upper`` and the signed statistics.
    """
    if not float(lower) < float(upper):
        raise ValueError("'lower' has to be smaller than 'upper'")
    lo = noninferiority_test(x1, n1, x2, n2, lower, measure, "greater", method)
    hi = noninferiority_test(x1, n1, x2, n2, upper, measure, "less", method)
    return {
        "p_value": max(lo["p_value"], hi["p_value"]),
        "p_lower": lo["p_value"],
        "p_upper": hi["p_value"],
        "z_lower": lo["statistic"],
        "z_upper": hi["statistic"],
        "estimate": lo["estimate"],
    }


# ----------------------------------------------------------------------------------- stratified
@preview
def mantel_haenszel(x1, n1, x2, n2, alpha=0.05, correct=True):
    """Cochran-Mantel-Haenszel analysis of ``K`` strata of two independent samples.

    ``x1[k] / n1[k]`` and ``x2[k] / n2[k]`` are the successes and trials of the two groups in stratum ``k``.

    Returns
    -------
    dict
        ``chi2`` and ``p_value`` of the CMH test of conditional independence (with Yates' correction by default, as
        R's ``mantelhaen.test``), the Mantel-Haenszel pooled ``odds_ratio`` with its Robins-Breslow-Greenland
        confidence interval (``or_lower``, ``or_upper``), the pooled ``risk_ratio`` with its Greenland-Robins
        interval, and the per-stratum table.
    """
    a, n1a, c, n2a = (np.atleast_1d(np.asarray(v, dtype=float)) for v in (x1, n1, x2, n2))
    if not (a.shape == n1a.shape == c.shape == n2a.shape) or a.ndim != 1:
        raise ValueError("x1, n1, x2 and n2 have to be one-dimensional arrays of the same length")
    if (
        (a > n1a).any()
        or (c > n2a).any()
        or (a < 0).any()
        or (c < 0).any()
        or (n1a < 1).any()
        or (n2a < 1).any()
    ):
        raise ValueError(
            "counts have to satisfy 0 <= x <= n with positive sample sizes in every stratum"
        )
    if not 0 < alpha < 1:
        raise ValueError("'alpha' has to be strictly between 0 and 1")
    b, d = n1a - a, n2a - c
    n = n1a + n2a
    m1 = a + c  # successes
    m0 = b + d
    # CMH test
    mean = n1a * m1 / n
    var = n1a * n2a * m1 * m0 / (n**2 * (n - 1))
    ok = n > 1
    num = abs((a - mean)[ok].sum()) - (0.5 if correct else 0.0)
    chi2 = max(num, 0.0) ** 2 / var[ok].sum()
    p_value = float(stats.chi2.sf(chi2, 1))
    z = float(stats.norm.isf(alpha / 2))
    # Mantel-Haenszel odds ratio, Robins-Breslow-Greenland variance of its logarithm
    r = a * d / n
    s = b * c / n
    R, S_ = r.sum(), s.sum()
    out = {"chi2": float(chi2), "p_value": p_value}
    if S_ > 0 and R > 0:
        orr = R / S_
        p_ = (a + d) / n
        q_ = (b + c) / n
        var_log = (
            (p_ * r).sum() / (2 * R**2)
            + ((p_ * s + q_ * r).sum()) / (2 * R * S_)
            + (q_ * s).sum() / (2 * S_**2)
        )
        h = z * np.sqrt(var_log)
        out.update(
            odds_ratio=float(orr), or_lower=float(orr * np.exp(-h)), or_upper=float(orr * np.exp(h))
        )
    else:
        out.update(
            odds_ratio=float("nan") if S_ == 0 and R == 0 else (np.inf if S_ == 0 else 0.0),
            or_lower=np.nan,
            or_upper=np.nan,
        )
    # Mantel-Haenszel risk ratio, Greenland-Robins variance of its logarithm
    rr_num = (a * n2a / n).sum()
    rr_den = (c * n1a / n).sum()
    if rr_num > 0 and rr_den > 0:
        rr = rr_num / rr_den
        var_log_rr = ((n1a * n2a * m1 - a * c * n) / n**2).sum() / (rr_num * rr_den)
        h = z * np.sqrt(var_log_rr)
        out.update(
            risk_ratio=float(rr), rr_lower=float(rr * np.exp(-h)), rr_upper=float(rr * np.exp(h))
        )
    else:
        out.update(risk_ratio=float("nan"), rr_lower=np.nan, rr_upper=np.nan)
    out["strata"] = pd.DataFrame(
        {
            "x1": a.astype(int),
            "n1": n1a.astype(int),
            "x2": c.astype(int),
            "n2": n2a.astype(int),
            "risk_difference": a / n1a - c / n2a,
        }
    )
    return out
