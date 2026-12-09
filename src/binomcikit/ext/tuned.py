"""Level-tuned intervals: a classical interval family with its quantile chosen to fit the coverage curve.

Konietschke & Brunner (2026), *Beyond exact and asymptotic: optimization-based tuning of confidence
intervals for proportions*, Statistical Papers 67:115, generalise Reiczigel (2003). Keep the analytic form
of an interval family fixed, treat its quantile ``gamma`` as a tuning parameter, and choose it to minimise
a risk functional of the *exact* coverage curve ``C_n(p; gamma)``:

* ``"acd"`` -- the absolute deviation of the **average** coverage from ``1 - alpha``,
  ``|int_0^1 C_n(p) dp - (1 - alpha)|`` (their eq. 8);
* ``"l2"`` -- the integrated **squared** deviation ``int_0^1 (C_n(p) - (1 - alpha))^2 dp`` (eq. 7).

Four families (their eq. 9 and 2): Wilson, Agresti-Coull, logit and Clopper-Pearson. ``gamma`` is the
normal quantile for the first three; for Clopper-Pearson it enters as the one-sided tail probability
``pi = 1 - Phi(gamma)`` (classically ``alpha / 2``), so all four are tuned on the same scale.

How the optimum is found here
-----------------------------
* **ACD is exact.** The average coverage is ``(n+1)^-1 * sum_x [I_U(x+1, n-x+1) - I_L(x+1, n-x+1)]``
  with ``I`` the regularised incomplete beta function, continuous and increasing in ``gamma``, so the
  minimiser is the root of ``mean coverage = 1 - alpha`` (found with ``brentq``); the risk is then 0.
* **L2 is numerical.** The integral is taken over a midpoint grid of ``grid`` points in ``(0, 1)``
  (default 10^5). Because every family's limits are non-decreasing in ``x``, the coverage at ``p`` is a
  difference of two binomial CDFs, so one evaluation costs ``O(grid)``. The risk is a step-like function
  of ``gamma`` (Konietschke & Brunner, Remark 1), so the search is a coarse scan followed by a bounded
  refinement; the minimiser is only defined to about three decimals.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy import optimize, special, stats

from ._common import check_x, single, table, validate

FAMILIES = ("wilson", "agresti-coull", "logit", "clopper-pearson")
CRITERIA = ("acd", "l2")
_ALIASES = {"mean": "acd", "average": "acd", "mse": "l2", "squared": "l2"}
_CODES = {"wilson": "WTU", "agresti-coull": "ATU", "logit": "LTU", "clopper-pearson": "CTU"}


def _family(family):
    key = str(family).lower().strip()
    if key not in FAMILIES:
        raise ValueError(f"unknown family {family!r}; choose from {list(FAMILIES)}")
    return key


def _criterion(tune):
    key = str(tune).lower().strip()
    key = _ALIASES.get(key, key)
    if key not in CRITERIA:
        raise ValueError(f"unknown tuning criterion {tune!r}; choose 'acd' or 'l2'")
    return key


def _raw_limits(family, n, g):
    """Unclamped ``(lower, upper)`` of ``family`` at tuning quantile ``g`` for every ``x``."""
    x = np.arange(n + 1)
    p = x / n
    if family == "wilson":
        centre = (p + g * g / (2 * n)) / (1 + g * g / n)
        half = g / (1 + g * g / n) * np.sqrt(p * (1 - p) / n + g * g / (4 * n * n))
        return centre - half, centre + half
    if family == "agresti-coull":
        nt = n + g * g
        pt = (x + g * g / 2) / nt
        half = g * np.sqrt(pt * (1 - pt) / nt)
        return pt - half, pt + half
    pi = stats.norm.sf(g)
    lower = np.zeros(n + 1)
    upper = np.ones(n + 1)
    if family == "clopper-pearson":
        lower[1:] = stats.beta.ppf(pi, x[1:], n - x[1:] + 1)
        upper[:-1] = stats.beta.ppf(1 - pi, x[:-1] + 1, n - x[:-1])
        return lower, upper
    # logit; the undefined boundary rows come from inverting the binomial test at tail probability pi
    inner = slice(1, n)
    s = g * np.sqrt(1.0 / (n * p[inner] * (1 - p[inner])))
    lg = special.logit(p[inner])
    lower[inner] = special.expit(lg - s)
    upper[inner] = special.expit(lg + s)
    upper[0] = 1 - pi ** (1 / n)
    lower[n] = pi ** (1 / n)
    return lower, upper


def _limits(family, n, g):
    lo, hi = _raw_limits(family, n, g)
    return np.clip(lo, 0.0, 1.0), np.clip(hi, 0.0, 1.0)


def _mean_coverage(family, n, g):
    """Exact average coverage over p ~ U(0, 1)."""
    lo, hi = _limits(family, n, g)
    x = np.arange(n + 1)
    a, b = x + 1, n - x + 1
    return float((special.betainc(a, b, hi) - special.betainc(a, b, lo)).sum() / (n + 1))


def _coverage_on_grid(family, n, g, p):
    """Exact coverage at every ``p`` (limits are non-decreasing in ``x``, so coverage is a CDF difference)."""
    lo, hi = _limits(family, n, g)
    # x covers p  <=>  lo[x] <= p <= hi[x]; both limits are non-decreasing in x
    x_max = np.searchsorted(lo, p, side="right") - 1  # largest x with lo[x] <= p
    x_min = np.searchsorted(hi, p, side="left")  # smallest x with hi[x] >= p
    upper = special.bdtr(np.clip(x_max, 0, n), n, p) * (x_max >= 0)
    lower = np.where(x_min > 0, special.bdtr(np.clip(x_min - 1, 0, n), n, p), 0.0)
    return np.clip(upper - lower, 0.0, 1.0)


def _monotone(family, n, g):
    lo, hi = _limits(family, n, g)
    return bool(np.all(np.diff(lo) >= -1e-12) and np.all(np.diff(hi) >= -1e-12))


@lru_cache(maxsize=256)
def _tune(family, n, alpha, criterion, grid):
    z = float(stats.norm.isf(alpha / 2))
    target = 1.0 - alpha
    if criterion == "acd":
        f = lambda g: _mean_coverage(family, n, g) - target  # noqa: E731
        lo, hi = 1e-3, 10.0
        if f(hi) < 0:  # cannot reach the nominal average coverage
            return hi
        if f(lo) > 0:
            return lo
        return float(optimize.brentq(f, lo, hi, xtol=1e-12))
    p = (np.arange(grid) + 0.5) / grid

    def risk(g):
        return float(np.mean((_coverage_on_grid(family, n, g, p) - target) ** 2))

    scan = np.linspace(0.6 * z, 1.3 * z, 36)
    vals = [risk(g) for g in scan]
    k = int(np.argmin(vals))
    step = scan[1] - scan[0]
    res = optimize.minimize_scalar(
        risk,
        bounds=(scan[max(k - 1, 0)], scan[min(k + 1, len(scan) - 1)]),
        method="bounded",
        options={"xatol": step * 1e-3},
    )
    return float(res.x) if res.fun <= vals[k] else float(scan[k])


def tune_gamma(n, alpha=0.05, family="wilson", criterion="acd", grid=100_000):
    """The tuned quantile ``gamma*`` of a classical interval family (Konietschke & Brunner 2026).

    Parameters
    ----------
    n : int
        Number of trials.
    alpha : float, default 0.05
        Significance level (the target coverage is ``1 - alpha``).
    family : {"wilson", "agresti-coull", "logit", "clopper-pearson"}
        The interval family whose quantile is tuned.
    criterion : {"acd", "l2"}
        ``"acd"`` makes the *average* coverage over ``p`` exactly ``1 - alpha``;
        ``"l2"`` minimises the integrated squared deviation of the coverage curve.
    grid : int, default 100000
        Midpoint grid for the ``"l2"`` integral (ignored for ``"acd"``, which is exact).

    Returns
    -------
    float
        ``gamma*`` on the normal-quantile scale; the classical value is ``norm.isf(alpha / 2)``.
        For Clopper-Pearson the tail probability it stands for is ``1 - norm.cdf(gamma*)``.

    Examples
    --------
    >>> import binomcikit as bk
    >>> round(bk.tune_gamma(10, 0.05, "wilson", "acd"), 3)
    1.92
    """
    n = validate(n, alpha)
    return _tune(_family(family), n, float(alpha), _criterion(criterion), int(grid))


def _build(family, n, alp, tune, gamma):
    n = validate(n, alp)
    fam = _family(family)
    g = float(gamma) if gamma is not None else _tune(fam, n, float(alp), _criterion(tune), 100_000)
    lo, hi = _raw_limits(fam, n, g)
    return table(_CODES[fam], lo, hi)


def _make(family):
    label = {
        "wilson": "Wilson",
        "agresti-coull": "Agresti-Coull",
        "logit": "logit",
        "clopper-pearson": "Clopper-Pearson",
    }[family]
    code = _CODES[family]

    def fn(n, alp, tune="acd", gamma=None):
        return _build(family, n, alp, tune, gamma)

    def fnx(x, n, alp, tune="acd", gamma=None):
        n = validate(n, alp)
        return single(fn(n, alp, tune=tune, gamma=gamma), check_x(x, n), code)

    fn.__doc__ = (
        f"Level-tuned {label} interval (Konietschke & Brunner 2026) for every ``x``.\n\n"
        f"The {'tail probability' if family == 'clopper-pearson' else 'normal quantile'} is replaced by "
        "the value ``gamma*`` that optimises the chosen criterion of the exact coverage curve "
        "(see :func:`binomcikit.tune_gamma`).\n\n"
        "Parameters\n----------\n"
        'tune : {"acd", "l2"}, default "acd"\n'
        '    ``"acd"``: average coverage exactly ``1 - alpha``; ``"l2"``: minimum integrated squared deviation.\n'
        "gamma : float, optional\n    Use this quantile instead of optimising.\n\n"
        "Returns\n-------\npandas.DataFrame\n"
        f"    ``x``, ``L{code}``, ``U{code}`` and the flags ``LABB``, ``UABB``, ``ZWI``.\n"
    )
    fnx.__doc__ = f"Level-tuned {label} interval for a single observed ``x``."
    return fn, fnx


citunedwilson, citunedwilsonx = _make("wilson")
citunedac, citunedacx = _make("agresti-coull")
citunedlogit, citunedlogitx = _make("logit")
citunedcp, citunedcpx = _make("clopper-pearson")
for _f, _n in (
    (citunedwilson, "citunedwilson"),
    (citunedwilsonx, "citunedwilsonx"),
    (citunedac, "citunedac"),
    (citunedacx, "citunedacx"),
    (citunedlogit, "citunedlogit"),
    (citunedlogitx, "citunedlogitx"),
    (citunedcp, "citunedcp"),
    (citunedcpx, "citunedcpx"),
):
    _f.__name__ = _f.__qualname__ = _n
