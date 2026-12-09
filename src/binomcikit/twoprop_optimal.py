"""Optimal exact intervals for the difference of two proportions: the "most probable" interval and the h-function method.

Cao, Wang & Xie (2025), *An optimal exact confidence interval for the difference of two independent binomial
proportions*, Statistical Methods in Medical Research 34, 98-110.

For ``X1 ~ Bin(n1, p1)``, ``X2 ~ Bin(n2, p2)`` and ``delta = p1 - p2`` with ``p1`` as the nuisance parameter
(``p1`` ranges over ``D(delta) = [max(0, delta), min(1, 1 + delta)]``), two steps:

1. **The most probable (MP) interval** ``C0``. Sterne's idea extended to a nuisance parameter: the statistic of a
   table ``(x1, x2)`` for ``H0: delta = delta0`` is the largest, over ``p1``, probability of the tables whose
   probability is no larger than that of the observed table,
   ``T_M = sup_{p1} Pr{f(X'; p1, delta0) <= f(x; p1, delta0)}``; its p-value is
   ``p_M = sup_{p1} Pr{T_M(X') <= T_M(x)}`` and ``C0`` is the set of ``delta0`` with ``p_M > alpha`` (the hull of it).
2. **The h-function method** (Wang 2010). Given *any* initial interval ``C = [L, U]``, take
   ``T_h(x; delta0) = min(delta0 - L(x), U(x) - delta0)`` as the statistic. Its p-value
   ``h(x; delta0) = sup_{p1} Pr{T_h(X') <= T_h(x)}`` is valid whatever ``C`` is, and the interval
   ``{delta0: h > alpha}`` is exact. If ``C`` is exact the result is a subset of ``C``; repeating until nothing changes gives
   the final improved interval ``C^IF``. The same step turns an *approximate* interval (hybrid score, fiducial) into an
   exact one.

Cost: every step evaluates all ``(n1 + 1)(n2 + 1)`` tables on a grid of ``delta0`` and of ``p1``, so these are for
small samples (a few seconds at ``n1 = n2 = 5``, about a minute at 10, minutes at 18). The whole table of intervals is
computed once per ``(n1, n2, alpha, kind)`` and cached.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from .twoprop_exact import _pmf_matrix

__all__ = ["optimal_table", "optimal_limits", "improve_table", "MAX_CELLS"]

MAX_CELLS = 400  # (n1 + 1) (n2 + 1): about 20 x 20
_TIE = 1e-9


def _joint(n1, n2, delta, p1):
    """``f(x1, x2; p1, delta)`` as an ``(m, P)`` matrix (tables in C order) over the nuisance grid ``p1``."""
    p2 = np.clip(p1 - delta, 0.0, 1.0)
    b1 = _pmf_matrix(n1, p1)  # (n1+1, P)
    b2 = _pmf_matrix(n2, p2)  # (n2+1, P)
    return (b1[:, None, :] * b2[None, :, :]).reshape((n1 + 1) * (n2 + 1), p1.size)


def _nuisance_grid(delta, points):
    lo, hi = max(0.0, delta), min(1.0, 1.0 + delta)
    if hi - lo < 1e-12:
        return np.array([lo])
    inner = lo + (np.arange(points) + 0.5) * (hi - lo) / points
    return np.concatenate([[lo], inner, [hi]])


def _tail_probability(stat, F):
    """``max over p1`` of ``sum_{x'} 1[stat(x') <= stat(x)] F[x', p1]`` for every table ``x`` at once."""
    order = np.argsort(stat, kind="stable")
    sorted_stat = stat[order]
    cum = np.cumsum(F[order, :], axis=0)
    scale = np.maximum(np.abs(stat), 1.0)
    pos = np.searchsorted(sorted_stat, stat + _TIE * scale, side="right") - 1
    return cum[pos, :].max(axis=1)


def _mp_statistic(F):
    """``T_M(x) = max over p1`` of ``Pr{f(X') <= f(x)}`` for every table (ties within 1e-12 included)."""
    m, P = F.shape
    out = np.zeros(m)
    for j in range(P):
        col = F[:, j]
        srt = np.sort(col)
        cum = np.cumsum(srt)
        pos = np.searchsorted(srt, col * (1 + 1e-12), side="right") - 1
        out = np.maximum(out, cum[pos])
    return out


def _grid_limits(values, deltas, alpha):
    """Hull of ``{delta0: values > alpha}`` for every table, with linear interpolation of the two crossings.

    ``values`` is ``(m, J)``. Returns ``(lower, upper)``.
    """
    m, J = values.shape
    above = values > alpha
    lower = np.empty(m)
    upper = np.empty(m)
    for i in range(m):
        idx = np.nonzero(above[i])[0]
        if (
            idx.size == 0
        ):  # not even the point estimate is accepted on the grid (cannot happen for exact tests)
            lower[i] = upper[i] = np.nan
            continue
        a, b = int(idx[0]), int(idx[-1])
        if a == 0:
            lower[i] = deltas[0]
        else:
            v0, v1 = values[i, a - 1], values[i, a]
            lower[i] = (
                deltas[a - 1] + (alpha - v0) / (v1 - v0) * (deltas[a] - deltas[a - 1])
                if v1 != v0
                else deltas[a]
            )
        if b == J - 1:
            upper[i] = deltas[-1]
        else:
            v0, v1 = values[i, b], values[i, b + 1]
            upper[i] = (
                deltas[b] + (v0 - alpha) / (v0 - v1) * (deltas[b + 1] - deltas[b])
                if v0 != v1
                else deltas[b]
            )
    return lower, upper


def _scan_deltas(step):
    n = int(round(2.0 / step))
    return np.linspace(-1.0, 1.0, n + 1)


def _mp_table(n1, n2, alpha, step, points):
    """Initial MP interval ``C0`` for every table (``p_M`` on a ``delta0`` grid; limits by interpolation)."""
    deltas = _scan_deltas(step)
    m = (n1 + 1) * (n2 + 1)
    pm = np.empty((m, deltas.size))
    for j, d in enumerate(deltas):
        F = _joint(n1, n2, float(d), _nuisance_grid(float(d), points))
        pm[:, j] = _tail_probability(_mp_statistic(F), F)
    lo, hi = _grid_limits(pm, deltas, alpha)
    return lo, hi


def improve_table(n1, n2, lower, upper, alpha=0.05, step=0.002, points=600, max_iter=12, tol=2e-5):
    """Apply the h-function method repeatedly to the interval ``(lower, upper)`` given for every table.

    ``lower`` and ``upper`` are arrays of length ``(n1 + 1) (n2 + 1)`` in C order of ``(x1, x2)``. Returns
    ``(history, final)`` where ``history[k]`` is the interval after ``k + 1`` steps (``C^I``, ``C^I2``, ...) and ``final``
    the converged ``C^IF``.
    """
    deltas = _scan_deltas(step)
    L = np.asarray(lower, dtype=float).copy()
    U = np.asarray(upper, dtype=float).copy()
    m = L.size
    grids = [(float(d), _nuisance_grid(float(d), points)) for d in deltas]
    history = []
    for _ in range(max_iter):
        hv = np.empty((m, deltas.size))
        for j, (d, p1) in enumerate(grids):
            F = _joint(n1, n2, d, p1)
            th = np.minimum(d - L, U - d)
            hv[:, j] = _tail_probability(th, F)
        newL, newU = _grid_limits(hv, deltas, alpha)
        newL = np.where(np.isnan(newL), L, newL)
        newU = np.where(np.isnan(newU), U, newU)
        history.append((newL.copy(), newU.copy()))
        done = max(np.abs(newL - L).max(), np.abs(newU - U).max()) < tol
        L, U = newL, newU
        if done:
            break
    return history, (L, U)


@lru_cache(maxsize=16)
def optimal_table(n1, n2, alpha=0.05, kind="mp-final", step=0.002, points=600):
    """Limits of an optimal exact interval for every table ``(x1, x2)``, as ``(lower, upper)`` arrays (C order).

    ``kind`` is ``"mp"`` (the initial MP interval ``C0``), ``"mp-improved"`` (one h-function step, ``C^I``) or
    ``"mp-final"`` (``C^IF``, repeated to convergence). Cached per ``(n1, n2, alpha, kind)``.
    """
    lo0, hi0 = _mp_table(n1, n2, alpha, step, points)
    if kind == "mp":
        return lo0, hi0
    history, final = improve_table(n1, n2, lo0, hi0, alpha, step, points)
    return history[0] if kind == "mp-improved" else final


def optimal_limits(x1, n1, x2, n2, alpha=0.05, kind="mp-final", max_cells=None):
    """Optimal exact ``(lower, upper)`` for ``p1 - p2`` at one observed table (see :func:`optimal_table`)."""
    cells = (n1 + 1) * (n2 + 1)
    limit = MAX_CELLS if max_cells is None else int(max_cells)
    if cells > limit:
        raise ValueError(
            f"the optimal exact interval enumerates all {cells} tables on a grid, above max_cells={limit}; "
            "pass a larger max_cells or use an asymptotic or exact unconditional method"
        )
    lo, hi = optimal_table(int(n1), int(n2), float(alpha), kind)
    i = int(x1) * (n2 + 1) + int(x2)
    return float(max(lo[i], -1.0)), float(min(hi[i], 1.0))
