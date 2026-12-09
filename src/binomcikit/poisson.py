"""Confidence intervals for a Poisson mean (a sibling problem to the binomial proportion).

A count ``x ~ Poisson(lambda)`` (events in an exposure; a rare-event count; the sum of ``k`` iid Poisson
counts is ``Poisson(k lambda)``) has the same discreteness problem as the binomial, and the same remedies.
Six two-sided ``(1 - alpha)`` intervals, each built from two one-sided tails of ``alpha / 2``:

``"garwood"``
    The exact (Clopper-Pearson-type) interval: ``[chi2_{a,2x}/2, chi2_{1-a,2x+2}/2]`` (Garwood 1936).
``"mid-p"``
    The mid-P interval (``lower = 0`` at ``x = 0``).
``"score"``
    Barker's score interval ``x + z^2/2 +/- z sqrt(x + z^2/4)``.
``"jeffreys"``
    The equal-tailed Jeffreys interval, ``Gamma(x + 1/2, 1)`` quantiles.
``"lac"``
    The **locally correct** interval of Garthwaite, Elfadaly & Moustafa (2026, *Statistica Neerlandica*
    80, e70034): each limit is chosen so that the coverage *averaged between consecutive coverage
    spikes* equals the nominal one-sided level -- the shortest interval with that property. Upper limits
    are found backwards from a large ``N`` (default 1000, started at the mid-P limit), lower limits forwards
    from ``l_0 = 0``.
``"admissible"``
    Wang, Yu & Zhang's (2025, *J. Appl. Stat.* 52, 687-701) admissible exact interval: Garwood shrunk one
    outcome at a time (``x = 0, 1, 2, ...``) until it cannot be shortened without losing ``1 - alpha``
    coverage. Exact, unique, a subset of Garwood at every ``x``; the cost is a sequential computation.

Notes
-----
``alpha`` is the *two-sided* level, as in the rest of the package; a one-sided limit at level
``1 - alpha/2`` is the lower or upper end of the two-sided interval.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, special, stats

from ._preview import preview

METHODS = ("garwood", "mid-p", "score", "jeffreys", "lac", "admissible")
_ALIASES = {
    "exact": "garwood",
    "cp": "garwood",
    "midp": "mid-p",
    "barker": "score",
    "locally-correct": "lac",
    "wang": "admissible",
    "refined-garwood": "admissible",
}
_LAC_N = 1000


def _method(method):
    key = str(method).lower().strip()
    key = _ALIASES.get(key, key)
    if key not in METHODS:
        raise ValueError(f"unknown method {method!r}; choose from {list(METHODS)}")
    return key


def _check(alpha, x=None):
    if not 0 < alpha < 1:
        raise ValueError("'alpha' has to be strictly between 0 and 1")
    if x is not None:
        x = np.asarray(x)
        if (x < 0).any() or (x != np.round(x)).any():
            raise ValueError("'x' has to be a non-negative integer")


# ------------------------------------------------------------------------ closed forms / roots
def _garwood(x, a):
    x = np.asarray(x, dtype=float)
    with np.errstate(invalid="ignore"):
        lo = np.where(x > 0, 0.5 * stats.chi2.ppf(a, 2 * np.maximum(x, 1)), 0.0)
    return lo, 0.5 * stats.chi2.ppf(1 - a, 2 * x + 2)


def _score(x, a):
    z2 = stats.norm.isf(a) ** 2
    x = np.asarray(x, dtype=float)
    mid, half = x + z2 / 2, np.sqrt(x * z2 + z2 * z2 / 4)
    return np.maximum(mid - half, 0.0), mid + half


def _jeffreys(x, a):
    x = np.asarray(x, dtype=float)
    return stats.gamma.ppf(a, x + 0.5), stats.gamma.ppf(1 - a, x + 0.5)


def _midp_one(x, a):
    """Mid-P limits for one count (``lower = 0`` at ``x = 0``)."""
    glo, ghi = _garwood(x, a)
    ghi = float(ghi) * 1.5 + 5
    lo = 0.0
    if x > 0:
        f = lambda lam: stats.poisson.sf(x, lam) + 0.5 * stats.poisson.pmf(x, lam) - a  # noqa: E731
        lo = float(optimize.brentq(f, 1e-12, ghi, xtol=1e-13))
    g = (
        lambda lam: stats.poisson.cdf(x - 1, lam) + 0.5 * stats.poisson.pmf(x, lam) - a
    )  # noqa: E731
    hi = float(optimize.brentq(g, 1e-12, ghi, xtol=1e-13))
    return lo, hi


def _midp(x, a):
    x = np.atleast_1d(np.asarray(x))
    out = np.array([_midp_one(int(v), a) for v in x.ravel()])
    return out[:, 0].reshape(x.shape), out[:, 1].reshape(x.shape)


# ------------------------------------------------------------------------------------ LAC
def _int_upper(i, u):
    """``int_0^u P(X >= i | t) dt`` for a Poisson mean ``t`` (``i >= 1``): ``u P(i, u) - i P(i+1, u)``."""
    return u * special.gammainc(i, u) - i * special.gammainc(i + 1, u)


def _int_lower(i, u):
    """``int_0^u P(X <= i | t) dt`` (``i >= 0``): ``u - int_0^u P(X >= i+1 | t) dt``."""
    return u - _int_upper(i + 1, u)


def _lac_upper(xmax, a, n_start=_LAC_N):
    """Upper limits ``u_0..u_xmax`` of the LAC interval (average coverage between spikes = ``1 - a``)."""
    n = max(n_start, 2 * xmax + 600)
    u = np.empty(n + 1)
    u[n] = _midp_one(n, a)[1]  # the start: a standard method at a value far above any x of interest
    for i in range(n, 0, -1):
        ui = u[i]

        def m(t, i=i, ui=ui):
            return (_int_upper(i, ui) - _int_upper(i, t)) / (ui - t) - (1 - a)

        # (the bracket stops just short of u_i: the closed-form average loses precision as t -> u_i)
        t_hi = ui * (1 - 1e-6)
        if m(0.0) >= 0:
            u[i - 1] = 0.0
        elif m(t_hi) <= 0:
            u[i - 1] = t_hi
        else:
            u[i - 1] = optimize.brentq(m, 0.0, t_hi, xtol=1e-13)
    return u[: xmax + 1]


def _lac_lower(xmax, a):
    """Lower limits ``l_0..l_xmax`` (``l_0 = 0``; ``l_{i+1}`` from ``l_i``)."""
    lo = np.zeros(xmax + 1)
    for i in range(xmax):
        li = lo[i]

        def m(t, i=i, li=li):
            return (_int_lower(i, t) - _int_lower(i, li)) / (t - li) - (1 - a)

        t_lo = li + 1e-6 * (li + 1.0)  # (closed-form average loses precision as t -> l_i)
        hi = li + 5.0 + 4 * np.sqrt(li + 1)
        while m(hi) > 0:
            hi *= 2
        lo[i + 1] = t_lo if m(t_lo) <= 0 else optimize.brentq(m, t_lo, hi, xtol=1e-13)
    return lo


# --------------------------------------------------------------------------- admissible (Wang)
def _feasible(alpha, L_old, U_old, L_new, U_new, lg):
    """Is the candidate ``(L_new, U_new)`` a valid ``1 - alpha`` interval, given that the old one is?

    Wang et al. (2025, eq. 8): only the points where the coverage function changed need checking. Limits are
    non-decreasing in ``x``; the infimum coverage over ``lambda > 0`` sits just outside a limit.
    """
    if np.any(np.diff(L_new) < -1e-15) or np.any(np.diff(U_new) < -1e-15) or np.any(U_new < L_new):
        return False
    S = np.nonzero((L_new != L_old) | (U_new != U_old))[0]
    if S.size == 0:
        return True
    x = np.arange(L_new.size, dtype=float)
    target = 1.0 - alpha - 1e-12

    def left(L, U, p):
        return (L[:, None] < p[None, :]) & (p[None, :] <= U[:, None])

    def right(L, U, p):
        return (L[:, None] <= p[None, :]) & (p[None, :] < U[:, None])

    for mem, pts in ((left, L_new[L_new > 0]), (right, U_new)):
        changed = mem(L_new[S], U_new[S], pts) != mem(L_old[S], U_old[S], pts)
        check = pts[changed.any(axis=0)]
        if check.size == 0:
            continue
        pmf = np.exp(x[:, None] * np.log(check)[None, :] - check[None, :] - lg[:, None])
        cover = (pmf * mem(L_new, U_new, check)).sum(axis=0)
        if cover.min() < target:
            return False
    return True


def _max_true(pred, lo, hi):
    if hi <= lo:
        return lo
    if pred(hi):
        return hi
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if pred(mid):
            lo = mid
        else:
            hi = mid
    return lo


def _min_true(pred, lo, hi):
    if hi <= lo or pred(lo):
        return lo
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return hi


def _admissible(xmax, a):
    """Wang, Yu & Zhang's admissible Poisson intervals ``C^A(0..xmax)`` (shrinking Garwood from ``x = 0``)."""
    alpha = 2 * a
    big = xmax + int(12 * np.sqrt(xmax + 10)) + 100
    xs = np.arange(big + 1)
    L, U = (v.copy() for v in _garwood(xs, a))
    L2, U2 = _garwood(xs, alpha)  # the 1 - 2 alpha interval bounds how far a limit can move
    lg = special.gammaln(xs + 1.0)
    for x0 in range(xmax + 1):

        def cand(lo_, hi_, x0=x0):
            Ln, Un = L.copy(), U.copy()
            Ln[x0], Un[x0] = lo_, hi_
            Ln[x0 + 1 :] = np.maximum(Ln[x0 + 1 :], lo_)
            return Ln, Un

        if x0 == 0:
            a0 = 0.0  # L(0) = 0 is forced
        else:
            a_lo = max(L[x0], L[x0 - 1])
            a0 = _max_true(
                lambda t: _feasible(alpha, L, U, cand(t, U[x0])[0], cand(t, U[x0])[1], lg),
                a_lo,
                max(L2[x0], a_lo),
            )
        b_hi = U[x0]
        b_lo = min(max(U2[x0], U[x0 - 1] if x0 > 0 else 0.0), b_hi)
        b0 = _min_true(
            lambda t: _feasible(alpha, L, U, cand(a0, t)[0], cand(a0, t)[1], lg), b_lo, b_hi
        )
        L, U = cand(a0, b0)
    return L[: xmax + 1], U[: xmax + 1]


# --------------------------------------------------------------------------------- public API
@preview
def poisson_limits(x_max, alpha=0.05, method="lac"):
    """Lower and upper ``(1 - alpha)`` limits for a Poisson mean, for every count ``x = 0..x_max``.

    Parameters
    ----------
    x_max : int
        Largest count.
    alpha : float, default 0.05
        Two-sided level; each tail has ``alpha / 2``.
    method : str
        ``"garwood"``, ``"mid-p"``, ``"score"``, ``"jeffreys"``, ``"lac"`` (locally correct) or
        ``"admissible"`` (Wang); see the module docstring.

    Returns
    -------
    tuple of numpy.ndarray
        ``(lower, upper)``, each of length ``x_max + 1``.

    Examples
    --------
    >>> import binomcikit as bk
    >>> lo, hi = bk.poisson_limits(5, 0.05, "garwood")
    >>> round(float(hi[0]), 3)                      # -ln(alpha/2): the "rule of 3.7"
    3.689
    """
    _check(alpha)
    if int(x_max) != x_max or x_max < 0:
        raise ValueError("'x_max' has to be a non-negative integer")
    x_max = int(x_max)
    a = alpha / 2
    key = _method(method)
    xs = np.arange(x_max + 1)
    if key == "garwood":
        lo, hi = _garwood(xs, a)
    elif key == "score":
        lo, hi = _score(xs, a)
    elif key == "jeffreys":
        lo, hi = _jeffreys(xs, a)
    elif key == "mid-p":
        lo, hi = _midp(xs, a)
    elif key == "lac":
        lo, hi = _lac_lower(x_max, a), _lac_upper(x_max, a)
    else:
        lo, hi = _admissible(x_max, a)
    return np.asarray(lo, dtype=float), np.asarray(hi, dtype=float)


@preview
def poisson_interval(x, alpha=0.05, method="lac"):
    """The ``(1 - alpha)`` interval ``(lower, upper)`` for a Poisson mean given the observed count ``x``.

    >>> import binomcikit as bk
    >>> lo, hi = bk.poisson_interval(1522, 0.05, "garwood")      # earthquakes of magnitude > 6 in 11 years
    >>> round(lo, 4), round(hi, 4)
    (1446.4878, 1600.4315)
    """
    _check(alpha, x)
    if int(x) != x or x < 0:
        raise ValueError("'x' has to be a non-negative integer")
    x = int(x)
    key = _method(method)
    if key in ("garwood", "score", "jeffreys", "mid-p"):
        lo, hi = _single(x, alpha / 2, key)
        return float(lo[0]), float(hi[0])
    lo, hi = poisson_limits(x, alpha, key)
    return float(lo[x]), float(hi[x])


def _single(x, a, key):
    fn = {"garwood": _garwood, "score": _score, "jeffreys": _jeffreys, "mid-p": _midp}[key]
    lo, hi = fn(np.array([x]), a)
    return lo, hi
