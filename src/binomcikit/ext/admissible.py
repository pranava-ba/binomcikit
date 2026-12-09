"""Wang's admissible exact interval: the refined Clopper-Pearson interval.

Wang (2014), *An iterative construction of confidence intervals for a proportion*, Statistica Sinica 24,
1389-1410, builds exact ``1 - alpha`` intervals that **cannot be shortened** (admissible under set
inclusion) by "squeezing one outcome at a time": starting from Clopper-Pearson, raise the lower limit and
lower the upper limit at ``x = [n/2], [n/2] - 1, ..., 0`` (each time together with its mirror image
``n - x``) as far as the infimum coverage probability stays at least ``1 - alpha``, under

* symmetry ``U(x) = 1 - L(n - x)`` and
* monotonicity ``L`` and ``U`` non-decreasing in ``x``.

The result is unique (no tuning choices), is a sub-interval of Clopper-Pearson at every ``x`` and is the
interval Wang recommends for practice ("refined Clopper-Pearson"). The fast form implemented here is
Wang, Yu & Zhang (2025, *J. Appl. Stat.* 52, 687-701): a step changes the interval only at one or two
outcomes, so the infimum coverage need only be checked at the few candidate points where the coverage
function actually changed (their eq. 8), not at all ``n + 1``; each limit is then a bisection.

Infimum coverage is exact (H. Wang 2007, Statist. Sinica 17): for monotone limits it is attained at the left limits
``L(j)-`` and right limits ``U(j)+``, so it is evaluated there rather than on a grid.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from ._common import check_x, single, table, validate

_TOL = 1e-12  # coverage slack: the limits solve ICP = 1 - alpha to ~ this accuracy


def _cp_lower(n, alpha):
    """Clopper-Pearson lower limits at two-sided level ``1 - alpha`` (``L(0) = 0``)."""
    x = np.arange(n + 1)
    lo = np.zeros(n + 1)
    lo[1:] = stats.beta.ppf(alpha / 2, x[1:], n - x[1:] + 1)
    return lo


def _mem_left(L, U, p):
    """Membership of ``p-`` (left limit): ``L(x) < p <= U(x)``; rows are ``x``, columns are ``p``."""
    return (L[:, None] < p[None, :]) & (p[None, :] <= U[:, None])


def _mem_right(L, U, p):
    """Membership of ``p+`` (right limit): ``L(x) <= p < U(x)``."""
    return (L[:, None] <= p[None, :]) & (p[None, :] < U[:, None])


def _feasible(n, alpha, L_old, L_new):
    """Is the candidate ``L_new`` a valid ``1 - alpha`` interval, given that ``L_old`` is one?

    Wang et al. (2025, eq. 8): coverage of the candidate equals that of the old interval wherever the
    set of outcomes covering ``p`` is unchanged, and the old interval is exact; so only the candidate
    points at which an outcome whose interval changed enters or leaves need to be evaluated.
    """
    if np.any(np.diff(L_new) < -1e-15):
        return False
    U_old, U_new = 1.0 - L_old[::-1], 1.0 - L_new[::-1]
    S = np.nonzero((L_new != L_old) | (U_new != U_old))[0]
    if S.size == 0:
        return True
    x = np.arange(n + 1)
    target = 1.0 - alpha - _TOL
    for mem, pts in (
        (_mem_left, L_new[1:][L_new[1:] > 0]),
        (_mem_right, U_new[:-1][U_new[:-1] < 1]),
    ):
        if pts.size == 0:
            continue
        changed = mem(L_new[S], U_new[S], pts) != mem(L_old[S], U_old[S], pts)
        check = pts[changed.any(axis=0)]
        if check.size == 0:
            continue
        cover = (stats.binom.pmf(x[:, None], n, check[None, :]) * mem(L_new, U_new, check)).sum(
            axis=0
        )
        if cover.min() < target:
            return False
    return True


def _max_true(pred, lo, hi):
    """Largest ``t`` in ``[lo, hi]`` with ``pred(t)`` true, for a predicate true up to a threshold."""
    if hi <= lo or pred(hi):
        return max(hi, lo) if pred(max(hi, lo)) else lo
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if pred(mid):
            lo = mid
        else:
            hi = mid
    return lo


def _min_true(pred, lo, hi):
    """Smallest ``t`` in ``[lo, hi]`` with ``pred(t)`` true, for a predicate true from a threshold up."""
    if lo >= hi or pred(lo):
        return lo
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return hi


def _squeeze(n, alpha, steps=None):
    """Lower limits of the refined Clopper-Pearson interval (the first ``steps`` squeezes if given)."""
    L = _cp_lower(n, alpha)
    L2 = _cp_lower(n, 2.0 * alpha)  # the 1 - 2 alpha interval: a bound for how far a limit can move
    x1 = n // 2
    done = 0
    if n % 2 == 0:  # a single middle outcome: L(x1) = d, U(x1) = 1 - d

        def cand_d(d):
            Ln = L.copy()
            Ln[x1] = d
            Ln[x1 + 1 :] = np.maximum(Ln[x1 + 1 :], d)
            return Ln

        d = _max_true(lambda t: _feasible(n, alpha, L, cand_d(t)), L[x1], max(L2[x1], L[x1]))
        L = cand_d(d)
        done += 1
        top = x1 - 1
    else:
        top = x1
    for x0 in range(top, -1, -1):
        if steps is not None and done >= steps:
            break
        m = n - x0

        def cand(a, b, x0=x0, m=m):
            Ln = L.copy()
            Ln[x0] = a
            Ln[m] = 1.0 - b
            Ln[m + 1 :] = np.maximum(Ln[m + 1 :], 1.0 - b)
            return Ln

        b0 = 1.0 - L[m]
        a = _max_true(lambda t: _feasible(n, alpha, L, cand(t, b0)), L[x0], max(L2[x0], L[x0]))
        b_lo = min(1.0 - L2[m], b0)
        # Compare with the already-accepted cand(a, b0), not with L: the coverage at the point that
        # fixed ``a`` sits exactly on the tolerance, and re-testing it here lets 1e-16 rounding (which
        # differs between SciPy releases) decide whether ``b`` can move at all.
        La = cand(a, b0)
        b = _min_true(lambda t: _feasible(n, alpha, La, cand(a, t)), b_lo, b0)
        L = cand(a, b)
        done += 1
    return L


def ciadmissible(n, alp):
    r"""Wang's admissible exact interval (refined Clopper-Pearson) for every ``x``.

    The shortest-possible shrinkage of Clopper-Pearson that keeps the infimum coverage probability at
    least ``1 - alpha``, built by squeezing one outcome at a time from the middle outward (Wang 2014;
    fast algorithm of Wang, Yu & Zhang 2025). Admissible: no interval can be a proper subset of it at
    every ``x`` and still be exact. Unique, symmetric (``U(x) = 1 - L(n - x)``), monotone, and a subset
    of Clopper-Pearson at every ``x``; the price is a computation that is far heavier than a closed form
    (a few seconds at ``n = 500``).

    Returns
    -------
    pandas.DataFrame
        ``x``, ``LADM``, ``UADM`` and the flags ``LABB``, ``UABB``, ``ZWI``.
    """
    n = validate(n, alp)
    if not 0 < alp <= 0.5:
        raise ValueError(
            "'alpha' has to be in (0, 0.5] (the construction uses the 1 - 2*alpha interval)"
        )
    L = _squeeze(n, alp)
    return table("ADM", L, 1.0 - L[::-1])


def ciadmissiblex(x, n, alp):
    """Wang's admissible exact interval for a single observed ``x``."""
    n = validate(n, alp)
    return single(ciadmissible(n, alp), check_x(x, n), "ADM")
