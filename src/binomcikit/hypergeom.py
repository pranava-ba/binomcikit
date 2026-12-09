"""Exact confidence intervals for hypergeometric parameters (finite-population audits, capture-recapture).

``X ~ Hypergeometric(M, N, n)``: a simple random sample of ``n`` items without replacement from a population of
``N`` of which ``M`` have an attribute; ``X`` is the number in the sample with it. Two inference problems:

* **How many items in the population have the attribute?** (``N`` and ``n`` known, ``M`` unknown; a survey, an
  audit.) :func:`hypergeom_limits` / :func:`hypergeom_interval` give the interval for ``M`` (divide by ``N``
  for the proportion ``M / N``).
* **How big is the population?** (``M`` and ``n`` known, ``N`` unknown; capture-recapture -- ``M`` animals
  marked, ``n`` recaptured, ``x`` of them marked.) :func:`hypergeom_N_limits` / :func:`hypergeom_N_interval`.

Both parameters are *integers*, so the intervals are over integers. Two methods:

``"exact"``
    The Clopper-Pearson-type interval of Konijn (1973, *Statistical Theory of Sample Survey Design and Analysis*): the intersection of the smallest ``1 - alpha/2`` lower
    and upper one-sided intervals.
``"admissible"``
    Wang's (2015, *JASA* 110, 1491-1499; fast algorithm of Wang, Yu & Zhang 2025, *J. Appl. Stat.* 52, 687-701) admissible exact interval: the exact
    interval shrunk one outcome at a time until it cannot be shortened without losing ``1 - alpha`` coverage.
    For ``M`` the order is ``x = [n/2], ..., 0`` under the symmetry ``U(x) = N - L(n - x)``; for ``N`` it is
    ``x = 0, 1, ...`` (the limits are non-increasing in ``x`` and there is no symmetry).

Infimum coverage is checked, as in the binomial case, only at the integer parameter values just outside a limit
(``L - 1`` and ``U + 1``) where the coverage function changed in the current step (Wang et al. 2025, eq. 8).
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from ._preview import preview

METHODS = ("exact", "admissible")
_ALIASES = {"cp": "exact", "konijn": "exact", "clopper-pearson": "exact", "wang": "admissible"}


def _method(method):
    key = _ALIASES.get(str(method).lower().strip(), str(method).lower().strip())
    if key not in METHODS:
        raise ValueError(f"unknown method {method!r}; choose from {list(METHODS)}")
    return key


def _check_int(name, v, lo=0):
    if int(v) != v or v < lo:
        raise ValueError(f"'{name}' has to be an integer >= {lo}")
    return int(v)


def _check_alpha(alpha):
    if not 0 < alpha < 1:
        raise ValueError("'alpha' has to be strictly between 0 and 1")


# --------------------------------------------------------------------------- exact (Konijn) for M
def _cp_lower_M(N, n, a):
    """Smallest ``M`` with ``P(X >= x | M) > a`` for every ``x = 0..n`` (``L(0) = 0``); vectorised bisection."""
    x = np.arange(n + 1)
    lo = np.zeros(n + 1, dtype=np.int64)  # P(X >= x | M = lo) <= a  (or x = 0: handled below)
    hi = np.full(n + 1, N, dtype=np.int64)  # P(X >= x | M = N) = 1 > a for x <= n
    while True:
        active = hi - lo > 1
        if not active.any():
            break
        mid = (lo + hi) // 2
        gt = stats.hypergeom.sf(x - 1, N, mid, n) > a
        hi = np.where(active & gt, mid, hi)
        lo = np.where(active & ~gt, mid, lo)
    out = hi.copy()
    out[0] = 0
    # M = 0 is itself acceptable when P(X >= x | 0) > a, which is only the case for x = 0
    return out


def _exact_M(N, n, alpha):
    L = _cp_lower_M(N, n, alpha / 2)
    return L, N - L[::-1]


# ----------------------------------------------------------------------- integer search helpers
def _max_true_int(pred, lo, hi):
    """Largest integer ``t`` in ``[lo, hi]`` with ``pred(t)`` true (``pred`` true up to a threshold)."""
    if hi <= lo:
        return lo
    if pred(hi):
        return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(mid):
            lo = mid
        else:
            hi = mid
    return lo


def _min_true_int(pred, lo, hi):
    """Smallest integer ``t`` in ``[lo, hi]`` with ``pred(t)`` true (``pred`` true from a threshold up)."""
    if hi <= lo or pred(lo):
        return lo
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return hi


def _feasible_M(N, n, alpha, L_old, U_old, L_new, U_new):
    """Validity of the candidate ``(L_new, U_new)`` for ``M``, given that the old interval is exact."""
    if np.any(np.diff(L_new) < 0) or np.any(np.diff(U_new) < 0) or np.any(U_new < L_new):
        return False
    S = np.nonzero((L_new != L_old) | (U_new != U_old))[0]
    if S.size == 0:
        return True
    x = np.arange(n + 1)
    pts = np.unique(np.concatenate([L_new[L_new > 0] - 1, U_new[U_new < N] + 1]))
    mem_new = (L_new[S, None] <= pts[None, :]) & (pts[None, :] <= U_new[S, None])
    mem_old = (L_old[S, None] <= pts[None, :]) & (pts[None, :] <= U_old[S, None])
    check = pts[(mem_new != mem_old).any(axis=0)]
    if check.size == 0:
        return True
    pmf = stats.hypergeom.pmf(x[:, None], N, check[None, :], n)
    inside = (L_new[:, None] <= check[None, :]) & (check[None, :] <= U_new[:, None])
    return bool(((pmf * inside).sum(axis=0) >= 1 - alpha - 1e-12).all())


def _admissible_M(N, n, alpha):
    L, U = _exact_M(N, n, alpha)
    L2 = _cp_lower_M(N, n, alpha)  # the 1 - 2 alpha interval: a bound on how far a limit can move
    U2 = N - L2[::-1]
    x1 = n // 2
    if n % 2 == 0:  # one middle outcome: L(x1) = d, U(x1) = N - d

        def cand_d(d):
            Ln = L.copy()
            Ln[x1] = d
            Ln[x1 + 1 :] = np.maximum(Ln[x1 + 1 :], d)
            return Ln, N - Ln[::-1]

        d = _max_true_int(
            lambda t: _feasible_M(N, n, alpha, L, U, *cand_d(t)),
            int(L[x1]),
            max(int(L2[x1]), int(L[x1])),
        )
        L, U = cand_d(d)
        top = x1 - 1
    else:
        top = x1
    for x0 in range(top, -1, -1):
        m = n - x0

        def cand(a, b, x0=x0, m=m):
            Ln = L.copy()
            Ln[x0] = a
            Ln[m] = N - b
            Ln[m + 1 :] = np.maximum(Ln[m + 1 :], N - b)
            return Ln, N - Ln[::-1]

        b0 = int(U[x0])
        if x0 == 0:
            a = 0  # L(0) = 0 is forced
        else:
            a = _max_true_int(
                lambda t: _feasible_M(N, n, alpha, L, U, *cand(t, b0)),
                int(L[x0]),
                max(int(L2[x0]), int(L[x0])),
            )
        b = _min_true_int(
            lambda t: _feasible_M(N, n, alpha, L, U, *cand(a, t)), min(int(U2[x0]), b0), b0
        )
        L, U = cand(a, b)
    return L, U


# ----------------------------------------------------------------------------------- public: M
@preview
def hypergeom_limits(N, n, alpha=0.05, method="admissible"):
    """Limits for the number ``M`` of items with the attribute, for every observed ``x = 0..n``.

    Parameters
    ----------
    N : int
        Population size.
    n : int
        Sample size (drawn without replacement), ``n <= N``.
    alpha : float, default 0.05
    method : {"admissible", "exact"}
        ``"exact"`` is Konijn's Clopper-Pearson-type interval; ``"admissible"`` is Wang's refinement of it
        (cannot be shortened, exact, a subset of the former at every ``x``).

    Returns
    -------
    tuple of numpy.ndarray
        ``(lower, upper)`` integer limits, each of length ``n + 1``.

    Examples
    --------
    >>> import binomcikit as bk
    >>> lo, hi = bk.hypergeom_limits(100, 10, 0.05, "exact")
    >>> int(lo[3]), int(hi[3])
    (8, 63)
    """
    _check_alpha(alpha)
    N, n = _check_int("N", N, 1), _check_int("n", n, 1)
    if n > N:
        raise ValueError("'n' cannot exceed 'N'")
    if _method(method) == "exact":
        lo, hi = _exact_M(N, n, alpha)
    else:
        if not alpha <= 0.5:
            raise ValueError("'alpha' has to be at most 0.5 for the admissible interval")
        lo, hi = _admissible_M(N, n, alpha)
    return lo.astype(int), hi.astype(int)


@preview
def hypergeom_interval(x, N, n, alpha=0.05, method="admissible"):
    """The ``(1 - alpha)`` interval ``(lower, upper)`` for ``M`` given ``x`` of the ``n`` sampled have the attribute.

    >>> import binomcikit as bk
    >>> bk.hypergeom_interval(355, 150143, 493, 0.05, "exact")[0] > 100000
    True
    """
    x = _check_int("x", x)
    lo, hi = hypergeom_limits(N, n, alpha, method)
    if x > n:
        raise ValueError("'x' cannot exceed 'n'")
    return int(lo[x]), int(hi[x])


# ------------------------------------------------------------------ capture-recapture: N unknown
# X ~ Hyper(M, N, n): M marked in a population of N, n recaptured, X of them marked. X decreases
# (stochastically) as N grows, so P(X <= x | N) increases in N, and the limits are non-increasing in x.
def _largest_N(pred, nmin):
    """Largest ``N >= nmin`` with ``pred(N)`` true (``pred`` true for small ``N``, true at ``nmin``)."""
    lo, hi = nmin, max(2 * nmin, 16)
    while pred(hi):
        lo, hi = hi, hi * 2
        if hi > 10**15:
            return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(mid):
            lo = mid
        else:
            hi = mid
    return lo


def _smallest_N(pred, nmin):
    """Smallest ``N >= nmin`` with ``pred(N)`` true (``pred`` true for large ``N``)."""
    if pred(nmin):
        return nmin
    lo, hi = nmin, max(2 * nmin, 16)
    while not pred(hi):
        lo, hi = hi, hi * 2
        if hi > 10**15:
            return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return hi


def _exact_N(M, n, a):
    """Konijn-type limits for ``N``, ``x = 0..min(M, n)`` (Wang et al. 2025, eqs. 21-22)."""
    xm, nmin = min(M, n), max(M, n)
    L = np.empty(xm + 1)
    U = np.empty(xm + 1)
    for x in range(xm + 1):
        # lower: the smallest N with P(X <= x | N) > a (any N when x = min(M, n))
        L[x] = (
            nmin
            if x == xm
            else _smallest_N(lambda N_, x=x: stats.hypergeom.cdf(x, N_, M, n) > a, nmin)
        )
        # upper: the largest N with P(X >= x | N) > a (unbounded when x = 0)
        U[x] = (
            np.inf
            if x == 0
            else _largest_N(lambda N_, x=x: stats.hypergeom.sf(x - 1, N_, M, n) > a, nmin)
        )
    return L, U


def _feasible_N(M, n, alpha, L_old, U_old, L_new, U_new, nmin):
    """Validity of the candidate for ``N`` (non-increasing limits), given the old interval is exact."""
    if np.any(np.diff(L_new) > 0) or np.any(np.diff(U_new) > 0) or np.any(U_new < L_new):
        return False
    S = np.nonzero((L_new != L_old) | (U_new != U_old))[0]
    if S.size == 0:
        return True
    x = np.arange(L_new.size)
    fin = np.isfinite(U_new)
    pts = np.unique(np.concatenate([L_new[L_new > nmin] - 1, U_new[fin] + 1]).astype(np.int64))
    mem_new = (L_new[S, None] <= pts[None, :]) & (pts[None, :] <= U_new[S, None])
    mem_old = (L_old[S, None] <= pts[None, :]) & (pts[None, :] <= U_old[S, None])
    check = pts[(mem_new != mem_old).any(axis=0)]
    if check.size == 0:
        return True
    pmf = stats.hypergeom.pmf(x[:, None], check[None, :], M, n)
    inside = (L_new[:, None] <= check[None, :]) & (check[None, :] <= U_new[:, None])
    return bool(((pmf * inside).sum(axis=0) >= 1 - alpha - 1e-12).all())


def _admissible_N(M, n, alpha):
    a = alpha / 2
    nmin = max(M, n)
    L, U = _exact_N(M, n, a)
    L2, U2 = _exact_N(M, n, alpha)  # the 1 - 2 alpha interval bounds how far a limit can move
    for x0 in range(L.size):

        def cand(lo_, hi_, x0=x0):
            Ln, Un = L.copy(), U.copy()
            Ln[x0], Un[x0] = lo_, hi_
            Un[x0 + 1 :] = np.minimum(Un[x0 + 1 :], hi_)
            return Ln, Un

        a_hi = min(L2[x0], L[x0 - 1] if x0 > 0 else np.inf)
        a_new = _max_true_int(
            lambda t: _feasible_N(M, n, alpha, L, U, cand(t, U[x0])[0], cand(t, U[x0])[1], nmin),
            int(L[x0]),
            int(max(a_hi, L[x0])),
        )
        if np.isinf(U[x0]):
            b_new = np.inf  # x = 0: the upper limit must stay unbounded
        else:
            b_hi = int(min(U[x0], U[x0 - 1] if x0 > 0 else np.inf))
            b_lo = int(min(U2[x0], b_hi))
            b_new = _min_true_int(
                lambda t: _feasible_N(
                    M, n, alpha, L, U, cand(a_new, t)[0], cand(a_new, t)[1], nmin
                ),
                b_lo,
                b_hi,
            )
        L, U = cand(float(a_new), float(b_new))
    return L, U


@preview
def hypergeom_N_limits(M, n, alpha=0.05, method="admissible"):
    """Limits for the population size ``N`` (capture-recapture), for every ``x = 0..min(M, n)``.

    ``M`` individuals were marked and released; a later sample of ``n`` contained ``x`` marked ones. The upper
    limit at ``x = 0`` is infinite (no recaptures says nothing about how large the population is).

    Parameters
    ----------
    M : int
        Number marked.
    n : int
        Size of the recapture sample.
    alpha : float, default 0.05
    method : {"admissible", "exact"}
        Konijn's Clopper-Pearson-type interval, or Wang's admissible refinement of it.

    Returns
    -------
    tuple of numpy.ndarray
        ``(lower, upper)`` of length ``min(M, n) + 1``; ``upper`` is a float array with ``inf`` at ``x = 0``.

    Examples
    --------
    >>> import binomcikit as bk
    >>> lo, hi = bk.hypergeom_N_limits(194, 201, 0.05, "exact")     # Allen et al. 2019: 21 recaptured
    >>> int(lo[21]), int(hi[21])
    (1284, 2893)
    >>> lo, hi = bk.hypergeom_N_limits(194, 201, 0.05, "admissible")
    >>> int(lo[21]), int(hi[21])    # the admissible interval (Wang et al. 2025) is a subset of the exact one
    (1293, 2893)
    """
    _check_alpha(alpha)
    M, n = _check_int("M", M, 1), _check_int("n", n, 1)
    if _method(method) == "exact":
        lo, hi = _exact_N(M, n, alpha / 2)
    else:
        if not alpha <= 0.5:
            raise ValueError("'alpha' has to be at most 0.5 for the admissible interval")
        lo, hi = _admissible_N(M, n, alpha)
    return lo.astype(np.int64), hi


@preview
def hypergeom_N_interval(x, M, n, alpha=0.05, method="admissible"):
    """The ``(1 - alpha)`` interval ``(lower, upper)`` for the population size ``N`` given ``x`` marked recaptures."""
    x = _check_int("x", x)
    lo, hi = hypergeom_N_limits(M, n, alpha, method)
    if x >= lo.size:
        raise ValueError("'x' cannot exceed min(M, n)")
    return int(lo[x]), (float(hi[x]) if np.isinf(hi[x]) else int(hi[x]))
