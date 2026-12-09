r"""Exact **unconditional** confidence intervals for the difference of two proportions.

For ``X1 ~ Bin(n1, p1)`` and ``X2 ~ Bin(n2, p2)`` the interval is for ``delta = p1 - p2``. Each interval
is the set of ``delta0`` that an *exact* test fails to reject, where the test's p-value is the largest
tail probability over the nuisance parameter (``p1`` with ``p2 = p1 - delta0``), so coverage is at least
``1 - alpha`` for every ``(p1, p2)``, not only on average. Three constructions, after
Fagerland, Lydersen & Laake (2011), SMMR 24, section 4.2.5:

``"chan-zhang"``
    Two one-sided tests of size ``alpha / 2`` (the tail method) ordered by the Mee score statistic
    ``T = (d - delta0) / sqrt(q1 (1 - q1) / n1 + q2 (1 - q2) / n2)`` with ``(q1, q2)`` the maximum-likelihood
    estimates under ``p1 - p2 = delta0`` (Chan & Zhang 1999).
``"agresti-min"``
    One two-sided test of size ``alpha``: tables at least as extreme as the observed one in ``|T|``
    (Agresti & Min 2001).
``"santner-snell"``
    The tail method ordered by the unstandardised difference ``d = x1 / n1 - x2 / n2`` (Santner & Snell 1980).

**Berger-Boos restriction** (``berger_boos=gamma``, default 0 = off; Berger & Boos 1994, applied to these
tests by Chan & Zhang 1999, section 4). Instead of maximising the tail probability over the whole range of
the nuisance parameter, maximise over the part of it compatible with the data: two Clopper-Pearson
``100 (1 - gamma)%`` intervals ``(L1, U1)`` for ``p1`` and ``(L2, U2)`` for ``p2`` restrict ``p1`` to
``max(L1, L2 + delta0) <= p1 <= min(U1, U2 + delta0)``. The price is a penalty: each one-sided test is run at
``alpha / 2 - gamma`` (a two-sided test at ``alpha - 2 gamma``), so that the total error stays at most
``alpha`` (``P(p1 not in A1 or p2 not in A2) <= 2 gamma`` by Bonferroni). It removes conservatism when the
worst case sits far from the data, and costs a little width otherwise (Chan & Zhang's ``gamma = 0.001``;
StatXact's default is ``1e-6``).

The cost is ``O((n1 + 1)(n2 + 1))`` per nuisance value, so these are for small and moderate samples
(``(n1 + 1)(n2 + 1) <= 30000`` by default); beyond that use an asymptotic score method.

Numerics: the nuisance supremum is a coarse scan over ``p1`` refined around its best local maxima; the
interval is the hull of the ``delta0`` values the test accepts on a 101-point scan, with each end then
located by bisection. A confidence set made of two separate pieces narrower than the scan step could
therefore be missed; Agresti & Min note such sets are theoretically possible but rare.
"""

from __future__ import annotations

import numpy as np
from scipy.special import gammaln, xlog1py, xlogy
from scipy.stats import beta

__all__ = ["MAX_CELLS", "exact_limits"]

MAX_CELLS = 30_000
_KINDS = {"chan-zhang": "score", "agresti-min": "score", "santner-snell": "diff"}
_SCAN = 101
_BISECT = 22
_TIE = 1e-10


def _restricted_mle(p1_hat, p2_hat, n1, n2, delta):
    """Maximum-likelihood ``(p1, p2)`` subject to ``p1 - p2 = delta``, for every table at once.

    The likelihood equation is a cubic with a closed-form root (Miettinen & Nurminen 1985, appendix I);
    ``p1_hat`` and ``p2_hat`` are the observed proportions of all tables.
    """
    theta = n2 / n1
    a = 1.0 + theta
    b = -(1.0 + theta + p1_hat + theta * p2_hat + delta * (theta + 2.0))
    c = delta**2 + delta * (2.0 * p1_hat + theta + 1.0) + p1_hat + theta * p2_hat
    d = -p1_hat * delta * (1.0 + delta)
    v = b**3 / (3.0 * a) ** 3 - b * c / (6.0 * a**2) + d / (2.0 * a)
    u = np.sign(v) * np.sqrt(np.maximum(b**2 / (3.0 * a) ** 2 - c / (3.0 * a), 0.0))
    with np.errstate(all="ignore"):
        w = (np.pi + np.arccos(np.clip(v / u**3, -1.0, 1.0))) / 3.0
        q1 = 2.0 * u * np.cos(w) - b / (3.0 * a)
    q1 = np.where(u == 0.0, -b / (3.0 * a), q1)
    q1 = np.clip(q1, max(0.0, delta), min(1.0, 1.0 + delta))
    return q1, q1 - delta


def _statistics(n1, n2, delta, kind):
    """Ordering statistic of every table ``(x1, x2)`` as an ``(n1 + 1, n2 + 1)`` array."""
    p1 = (np.arange(n1 + 1) / n1)[:, None]
    p2 = (np.arange(n2 + 1) / n2)[None, :]
    diff = p1 - p2
    if kind == "diff":
        return diff
    q1, q2 = _restricted_mle(p1, p2, n1, n2, delta)
    var = q1 * (1.0 - q1) / n1 + q2 * (1.0 - q2) / n2
    num = diff - delta
    with np.errstate(all="ignore"):
        return np.where(
            var > 1e-300,
            num / np.sqrt(var),
            np.where(np.abs(num) < 1e-12, 0.0, np.sign(num) * np.inf),
        )


def _pmf_matrix(n, p):
    """``P(Bin(n, p) = k)`` for ``k = 0..n`` (rows) and every ``p`` (columns)."""
    k = np.arange(n + 1)[:, None]
    log_choose = gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)
    return np.exp(log_choose + xlogy(k, p[None, :]) + xlog1py(n - k, -p[None, :]))


def _sup_probability(region, n1, n2, delta, domain=None):
    """``max over p1`` of ``P(X in region)`` when ``p1 - p2 = delta``.

    ``domain = (L1, U1, L2, U2)`` restricts ``p1`` to ``[max(L1, L2 + delta), min(U1, U2 + delta)]`` (Berger-Boos);
    an empty restricted range gives probability 0.
    """
    lo, hi = max(0.0, delta), min(1.0, 1.0 + delta)
    if domain is not None:
        l1, u1, l2, u2 = domain
        lo, hi = max(lo, l1, l2 + delta), min(hi, u1, u2 + delta)
        if lo > hi + 1e-12:
            return 0.0
        hi = max(hi, lo)
    mask = region.astype(float)

    def evaluate(p):
        b1 = _pmf_matrix(n1, p)
        b2 = _pmf_matrix(n2, np.clip(p - delta, 0.0, 1.0))
        return np.einsum("ik,ij,jk->k", b1, mask, b2)

    if hi - lo < 1e-12:
        return float(evaluate(np.array([lo]))[0])
    grid = np.linspace(lo, hi, 81)
    vals = evaluate(grid)
    inner = np.arange(81)
    peak = np.where(
        (vals >= np.concatenate([[-1.0], vals[:-1]]))
        & (vals >= np.concatenate([vals[1:], [-1.0]])),
        inner,
        -1,
    )
    peaks = [int(i) for i in peak[peak >= 0]]
    peaks = sorted(peaks, key=lambda i: -vals[i])[:3] or [int(vals.argmax())]
    best = float(vals.max())
    for i in peaks:
        a, b = grid[max(i - 1, 0)], grid[min(i + 1, 80)]
        fine = np.linspace(a, b, 25)
        fv = evaluate(fine)
        j = int(fv.argmax())
        best = max(best, float(fv.max()))
        a, b = fine[max(j - 1, 0)], fine[min(j + 1, 24)]
        best = max(best, float(evaluate(np.linspace(a, b, 25)).max()))
    return min(best, 1.0)


def _accepts(x1, x2, n1, n2, delta, method, alpha, domain=None, gamma=0.0):
    """Is ``delta`` inside the confidence set of the observed table?"""
    stat = _statistics(n1, n2, delta, _KINDS[method])
    t0 = stat[x1, x2]
    if method == "agresti-min":
        return (
            _sup_probability(np.abs(stat) >= abs(t0) - _TIE, n1, n2, delta, domain)
            > alpha - 2 * gamma
        )
    tail = alpha / 2 - gamma
    if _sup_probability(stat >= t0 - _TIE, n1, n2, delta, domain) <= tail:
        return False
    return _sup_probability(stat <= t0 + _TIE, n1, n2, delta, domain) > tail


def _cp_interval(x, n, gamma):
    """Clopper-Pearson ``100 (1 - gamma)%`` interval for one proportion."""
    lo = 0.0 if x == 0 else float(beta.ppf(gamma / 2, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(1 - gamma / 2, x + 1, n - x))
    return lo, hi


def exact_limits(x1, n1, x2, n2, alpha, method, max_cells=None, berger_boos=0.0):
    """Exact unconditional ``(lower, upper)`` for ``p1 - p2`` (see the module docstring).

    Parameters
    ----------
    x1, n1, x2, n2 : int
        Successes and trials in each sample.
    alpha : float
        Significance level.
    method : {"chan-zhang", "agresti-min", "santner-snell"}
    max_cells : int, optional
        Refuse tables with ``(n1 + 1) * (n2 + 1)`` above this (default :data:`MAX_CELLS`).
    berger_boos : float, default 0
        The Berger-Boos ``gamma`` (see the module docstring); ``0`` maximises over the whole nuisance range.
        Must satisfy ``gamma < alpha / 2`` (``alpha / 4`` for ``"agresti-min"``).
    """
    if method not in _KINDS:
        raise ValueError(f"unknown exact method {method!r}")
    gamma = float(berger_boos)
    cap = alpha / 4 if method == "agresti-min" else alpha / 2
    if not 0 <= gamma < cap:
        raise ValueError(
            f"'berger_boos' has to be in [0, {cap:g}) for method {method!r} at alpha={alpha}"
        )
    domain = None
    if gamma > 0:
        domain = (*_cp_interval(x1, n1, gamma), *_cp_interval(x2, n2, gamma))
    limit = MAX_CELLS if max_cells is None else int(max_cells)
    cells = (n1 + 1) * (n2 + 1)
    if cells > limit:
        raise ValueError(
            f"{method!r} enumerates all {cells} tables, above max_cells={limit}; pass a larger max_cells "
            "or use an asymptotic method such as 'newcombe' or 'miettinen-nurminen' for samples this large"
        )
    estimate = x1 / n1 - x2 / n2
    scan = np.unique(np.concatenate([np.linspace(-1.0 + 1e-9, 1.0 - 1e-9, _SCAN), [estimate]]))
    inside = np.array(
        [_accepts(x1, x2, n1, n2, float(d), method, alpha, domain, gamma) for d in scan]
    )
    where = np.flatnonzero(inside)
    if where.size == 0:  # cannot happen (the estimate is always accepted); keep the failure loud
        raise RuntimeError("exact interval search found no accepted value of the difference")
    first, last = int(where[0]), int(where[-1])

    def locate(inner, outer):
        for _ in range(_BISECT):
            mid = 0.5 * (inner + outer)
            if _accepts(x1, x2, n1, n2, mid, method, alpha, domain, gamma):
                inner = mid
            else:
                outer = mid
        return inner

    lower = -1.0 if first == 0 else locate(float(scan[first]), float(scan[first - 1]))
    upper = 1.0 if last == scan.size - 1 else locate(float(scan[last]), float(scan[last + 1]))
    return max(lower, -1.0), min(upper, 1.0)
