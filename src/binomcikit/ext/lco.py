"""Length/Coverage Optimal (LCO) exact interval of Schilling & Doi (2014).

Schilling & Doi, *A coverage probability approach to finding an optimal binomial confidence procedure*,
The American Statistician 68, 133-145. For each true ``p`` the procedure picks an *acceptance interval*
``{l, ..., u}`` of outcomes; ``x`` has ``p`` in its confidence set iff ``l <= x <= u``. Among the acceptance
intervals whose probability is at least ``1 - alpha`` it takes one of **minimal span** ``u - l`` (so the
intervals are as short as possible) and the **highest** such curve (so coverage is as large as possible).
This is Sterne's rule; Sterne's confidence sets sometimes have *gaps* (they are not intervals), which LCO
repairs by substituting, on the offending stretch of ``p``, the next-highest curve of the same span
(their Steps 1-3):

1. for ``p`` in ``(0, 1/2]`` pick the highest curve ``AC(l-u)`` of minimal span with ``AC >= 1 - alpha``
   (ties: the larger ``l``);
2. whenever the choice moves from ``AC(l-u')`` to ``AC(l'-u')`` with ``l' < l`` (a gap would open for
   ``x = l'``), use ``AC((l'+1)-(u'+1))`` on that stretch instead;
3. ``p > 1/2`` follows by symmetry (equivariance).

Implementation: the paper evaluates a grid of step 1e-6; here the transitions between curves are located
**exactly** (a coarse grid to detect them, then bisection on the discrete choice to ~1e-13), so the limits
are those of the continuous procedure. ``adjust="mean"`` is the paper's *mean-coverage-adjusted* LCO: the
internal level is lowered until the average coverage over ``p`` equals ``1 - alpha`` (an approximate, shorter
procedure; their section 6).
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, special, stats

from ._common import check_x, single, table, validate

_EPS = 1e-13


def _windows(n, p, level):
    """Highest acceptance curve of minimal span at each ``p``: arrays ``(l, u)``.

    The best window of a given size for a unimodal pmf is the set of its most probable outcomes, so the
    minimal span is found by taking outcomes in decreasing order of probability until ``level`` is reached.
    """
    p = np.atleast_1d(np.asarray(p, dtype=float))
    x = np.arange(n + 1)
    pm = stats.binom.pmf(x[None, :], n, p[:, None])
    # larger x first among equal probabilities (the paper's tie rule: the larger l)
    order = np.argsort(-pm[:, ::-1], axis=1, kind="stable")
    order = n - order
    sp = np.take_along_axis(pm, order, axis=1)
    k = (np.cumsum(sp, axis=1) >= level - 1e-14).argmax(axis=1)
    mask = np.arange(n + 1)[None, :] <= k[:, None]
    lo = np.where(mask, order, n + 1).min(axis=1)
    hi = np.where(mask, order, -1).max(axis=1)
    return lo, hi


def _win(n, p, level):
    lo, hi = _windows(n, p, level)
    return int(lo[0]), int(hi[0])


def _transitions(n, level, grid):
    """Segments ``[(p_start, p_end, (l, u))]`` of the highest-minimal-span choice on ``(0, 1/2]``."""
    lo, hi = _windows(n, grid, level)
    win = list(zip(lo.tolist(), hi.tolist()))
    breaks = []  # (p, window before, window after)

    def refine(a, wa, b, wb):
        if b - a < _EPS:
            breaks.append((0.5 * (a + b), wa, wb))
            return
        m = 0.5 * (a + b)
        wm = _win(n, m, level)
        if wm != wa:
            refine(a, wa, m, wm)
        if wm != wb:
            refine(m, wm, b, wb)

    for i in range(len(grid) - 1):
        if win[i] != win[i + 1]:
            refine(float(grid[i]), win[i], float(grid[i + 1]), win[i + 1])
    segs = []
    start, cur = 0.0, win[0]
    for p, _, after in breaks:
        segs.append((start, p, cur))
        start, cur = p, after
    segs.append((start, 0.5, cur))
    return segs


def _grid(n):
    k = max(20000, 400 * n)
    small = np.geomspace(1e-10, 0.05, 400)
    return np.unique(np.concatenate([small, np.linspace(0.05, 0.5, k)]))


def _fixed_segments(n, level):
    """LCO segments ``[(p_start, p_end, l, u)]`` on ``(0, 1/2]`` after the gap repair (Steps 1-2)."""
    segs = _transitions(n, level, _grid(n))
    fixed = []
    for j, (a, b, (l, u)) in enumerate(segs):
        if j > 0:
            _, _, (pl, pu) = segs[j - 1]
            if l < pl and u == pu:  # Step 2: Sterne's choice would open a gap for x = l
                l, u = l + 1, u + 1
        fixed.append((a, b, l, u))
    return fixed


def _lco_limits(n, level):
    """``(lower, upper)`` arrays of the strict LCO procedure at coverage level ``level``."""
    fixed = _fixed_segments(n, level)
    lower = np.full(n + 1, np.inf)
    upper = np.full(n + 1, -np.inf)
    for a, b, l, u in fixed:
        for x in range(l, u + 1):  # p in (a, b]
            lower[x] = min(lower[x], a)
            upper[x] = max(upper[x], b)
        for x in range(n - u, n - l + 1):  # mirror image: p in (1 - b, 1 - a]
            lower[x] = min(lower[x], 1.0 - b)
            upper[x] = max(upper[x], 1.0 - a)
    return lower, upper


def _mean_coverage(n, lower, upper):
    x = np.arange(n + 1)
    a, b = x + 1, n - x + 1
    return float((special.betainc(a, b, upper) - special.betainc(a, b, lower)).sum() / (n + 1))


def cilco(n, alp, adjust=None):
    """Length/Coverage Optimal exact interval (Schilling & Doi 2014), for every ``x``.

    Among all exact (``>= 1 - alpha`` everywhere) intervals with symmetric, monotone limits and no gaps, LCO
    has minimal average length, and among those the highest coverage at every ``p``. It coincides with
    Sterne's interval wherever Sterne's confidence sets are intervals, and repairs the gaps elsewhere (about
    40 % of the cases with ``n <= 100``). Computed exactly (transitions located by bisection), not on the
    paper's 1e-6 grid.

    Parameters
    ----------
    adjust : {None, "mean"}, default None
        ``"mean"`` gives the paper's *mean-coverage-adjusted* LCO: an approximate procedure whose internal
        level is lowered until the coverage averaged over ``p`` is exactly ``1 - alpha`` (shorter intervals,
        coverage dips below ``1 - alpha`` on about 10-20 % of the ``p``-range; section 6 of the paper).

    Returns
    -------
    pandas.DataFrame
        ``x``, ``LLCO``, ``ULCO`` and the flags ``LABB``, ``UABB``, ``ZWI``.

    Notes
    -----
    Cost grows roughly like ``n^2``; the paper tabulates ``n <= 100``. LCO limits are not perfectly
    monotone in ``n`` (reversals up to 0.013 at ``n <= 100``) and not perfectly nested across levels
    (two violations in 10,300 comparisons), properties the paper documents.
    """
    n = validate(n, alp)
    if adjust not in (None, "mean"):
        raise ValueError("'adjust' has to be None or 'mean'")
    level = 1.0 - alp
    if adjust is None:
        lo, hi = _lco_limits(n, level)
        return table("LCO", lo, hi)

    def gap(lv):
        lo, hi = _lco_limits(n, lv)
        return _mean_coverage(n, lo, hi) - (1.0 - alp)

    # the internal level below 1 - alpha at which the mean coverage falls to nominal
    lv_lo = max(1.0 - alp - 0.5 * alp - 0.05, 0.5)
    if gap(lv_lo) > 0:
        lv_lo = 0.5
    lv = optimize.brentq(gap, lv_lo, level, xtol=1e-9)
    lo, hi = _lco_limits(n, lv)
    return table("LCO", lo, hi)


def cilcox(x, n, alp, adjust=None):
    """Length/Coverage Optimal interval for a single observed ``x``."""
    n = validate(n, alp)
    return single(cilco(n, alp, adjust=adjust), check_x(x, n), "LCO")
