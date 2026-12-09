"""Prevalence with an imperfect test (seroprevalence).

A survey of ``n1`` people gives ``x1`` positive tests.  The test has unknown
specificity (``x2`` of ``n2`` known-negative samples tested positive, so
``p2 = 1 - specificity``) and unknown sensitivity (``x3`` of ``n3``
known-positive samples tested positive, ``p3 = sensitivity``).  The test-positive
rate is ``p1 = (1 - pi) p2 + pi p3``, so the prevalence is the Rogan-Gladen
quantity

    pi = (p1 - p2) / (p3 - p2),      0 <= pi <= 1  (p2 <= p1 <= p3).

Methods follow DiCiccio, Ritzwoller, Romano and Shaikh (2022), *Confidence
Intervals for Seroprevalence*, Statistical Science 37(3), 306-321:

``"delta"``       delta-method (Wald) interval around the constrained MLE.
``"projection"``  box of Clopper-Pearson intervals with ``(1 - g)^3 = 1 - alpha``,
                  projected through the monotone map ``pi(p)``.
``"score"``       inversion of the Studentized statistic ``(pi_hat - pi0) / se(p0)``
                  with the variance evaluated at the restricted MLE (``pi~_{n,C}``).
``"phi"``         inversion of the linear statistic
                  ``p1_hat - (1 - pi0) p2_hat - pi0 p3_hat`` (``phi~_{n,C}``).
``"lr"``          likelihood-ratio inversion (``W_n``), chi-square(1) critical value.

``x`` and ``n`` are triples ``(x1, x2, x3)`` and ``(n1, n2, n3)``.
"""

from __future__ import annotations

import numpy as np
from scipy import optimize, stats
from scipy.special import xlog1py, xlogy

from ._preview import preview

METHODS = ("delta", "projection", "score", "phi", "lr")


def _check(x, n, alpha):
    x = np.asarray(x, dtype=float)
    n = np.asarray(n, dtype=float)
    if x.shape != (3,) or n.shape != (3,):
        raise ValueError("x and n must each have three entries (survey, specificity, sensitivity)")
    if np.any(n < 1) or np.any(x < 0) or np.any(x > n):
        raise ValueError("need 0 <= x_i <= n_i and n_i >= 1")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    return x, n


def _loglik(p, x, n):
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return float(np.sum(xlogy(x, p) + xlog1py(n - x, -p)))


def _boundary_mle(x, n, pi0):
    """MLE on the boundary pi0 in {0, 1}: p1 equals p2 (pi=0) or p3 (pi=1)."""
    a, b = (0, 1) if pi0 == 0 else (0, 2)  # the two groups that share a probability
    c = ({0, 1, 2} - {a, b}).pop()
    pooled = (x[a] + x[b]) / (n[a] + n[b])
    other = x[c] / n[c]
    p = np.empty(3)
    # the freed group must keep the ordering p2 <= p3
    ok = other >= pooled if c == 2 else other <= pooled
    p[[a, b]] = pooled
    p[c] = other if ok else pooled
    return p


def constrained_mle(x, n):
    """MLE of ``(p1, p2, p3)`` under ``p2 <= p1 <= p3``."""
    x, n = _check(x, n, 0.5)
    pc = x / n
    if pc[1] <= pc[0] <= pc[2]:
        return pc
    return _boundary_mle(x, n, 0 if pc[0] < pc[1] else 1)


@preview
def prevalence_estimate(x, n):
    """Constrained-MLE prevalence ``pi_hat`` in ``[0, 1]`` (NaN if ``p2 == p3``)."""
    p = constrained_mle(x, n)
    d = p[2] - p[1]
    return float("nan") if d <= 0 else float(np.clip((p[0] - p[1]) / d, 0.0, 1.0))


def _var_pi(p, n):
    p1, p2, p3 = p
    s = p * (1 - p) / n
    d = p3 - p2
    return s[0] / d**2 + (p1 - p3) ** 2 / d**4 * s[1] + (p2 - p1) ** 2 / d**4 * s[2]


def _restricted_mle(pi0, x, n, start=None):
    """MLE of ``p`` subject to ``p1 = (1 - pi0) p2 + pi0 p3`` and ``p2 <= p3``."""
    pc = x / n

    def f(q):
        p2, p3 = q
        return -_loglik(np.array([(1 - pi0) * p2 + pi0 * p3, p2, p3]), x, n)

    starts = [(max(pc[1], 1e-4), max(pc[2], pc[1] + 1e-3)), (0.005, 0.8), (0.02, 0.9)]
    if start is not None:
        starts.insert(0, start)
    cons = [{"type": "ineq", "fun": lambda q: q[1] - q[0]}]
    best = None
    for s in starts:
        r = optimize.minimize(
            f,
            x0=np.clip(s, 1e-6, 1 - 1e-6),
            bounds=[(1e-12, 1 - 1e-12)] * 2,
            constraints=cons,
            method="SLSQP",
            options={"ftol": 1e-14, "maxiter": 200},
        )
        if best is None or r.fun < best.fun:
            best = r
    assert best is not None
    p2, p3 = best.x
    return np.array([(1 - pi0) * p2 + pi0 * p3, p2, p3])


def _delta(x, n, alpha):
    p = constrained_mle(x, n)
    if p[2] <= p[1]:
        return 0.0, 1.0
    pi = float(np.clip((p[0] - p[1]) / (p[2] - p[1]), 0.0, 1.0))
    se = float(np.sqrt(_var_pi(p, n)))
    z = stats.norm.isf(alpha / 2)
    return max(0.0, pi - z * se), min(1.0, pi + z * se)


def _clopper_pearson(x, n, g):
    lo = stats.beta.ppf(g / 2, x, n - x + 1) if x > 0 else 0.0
    hi = stats.beta.ppf(1 - g / 2, x + 1, n - x) if x < n else 1.0
    return float(lo), float(hi)


def _projection(x, n, alpha):
    g = 1 - (1 - alpha) ** (1 / 3)
    (l1, u1), (l2, u2), (l3, u3) = (_clopper_pearson(x[i], n[i], g) for i in range(3))
    # pi(p) increases in p1 and decreases in p2 and p3 on the region p2 <= p1 <= p3;
    # the box is cut to that region, so the lower end is 0 when l1 <= u2.
    lo = (l1 - u2) / (u3 - u2) if l1 > u2 and u3 > u2 else 0.0
    hi = (u1 - l2) / (l3 - l2) if l3 > l2 else 1.0
    return max(0.0, min(1.0, lo)), max(0.0, min(1.0, hi))


def _statistic(method, x, n, pi_hat, p_hat):
    if method == "score":

        def stat(pi0, p0):
            v = _var_pi(p0, n)
            return abs(pi_hat - pi0) / np.sqrt(v) if v > 0 else np.inf

    elif method == "phi":

        def stat(pi0, p0):
            phi = p_hat[0] - (1 - pi0) * p_hat[1] - pi0 * p_hat[2]
            s = p0 * (1 - p0) / n
            v = s[0] + (1 - pi0) ** 2 * s[1] + pi0**2 * s[2]
            return abs(phi) / np.sqrt(v) if v > 0 else np.inf

    else:
        ll_hat = _loglik(p_hat, x, n)

        def stat(pi0, p0):
            return max(0.0, 2 * (ll_hat - _loglik(p0, x, n)))

    return stat


def _inversion(x, n, alpha, method):
    p_hat = constrained_mle(x, n)
    if p_hat[2] <= p_hat[1]:
        return 0.0, 1.0
    pi_hat = float(np.clip((p_hat[0] - p_hat[1]) / (p_hat[2] - p_hat[1]), 0.0, 1.0))
    stat = _statistic(method, x, n, pi_hat, p_hat)
    crit = stats.chi2.isf(alpha, 1) if method == "lr" else stats.norm.isf(alpha / 2)

    def excess(pi0):
        return stat(pi0, _restricted_mle(pi0, x, n)) - crit

    def end(target):
        # grid from pi_hat towards target (denser near pi_hat), then root-find
        if excess(target) <= 0:
            return target
        grid = pi_hat + (target - pi_hat) * np.linspace(0, 1, 41) ** 2
        for a, b in zip(grid[:-1], grid[1:]):
            if excess(b) > 0:
                lo, hi = (a, b)
                return float(optimize.brentq(excess, lo, hi, xtol=1e-9))
        return target

    return end(0.0), end(1.0)


@preview
def seroprevalence_interval(x, n, alpha=0.05, method="delta"):
    """Two-sided ``1 - alpha`` interval for the prevalence ``pi``.

    Parameters
    ----------
    x, n : length-3 sequences
        Positives and sizes for the survey, the known-negative (specificity)
        sample and the known-positive (sensitivity) sample.
    method : {"delta", "projection", "score", "phi", "lr"}
    """
    x, n = _check(x, n, alpha)
    if method == "delta":
        return _delta(x, n, alpha)
    if method == "projection":
        return _projection(x, n, alpha)
    if method in ("score", "phi", "lr"):
        return _inversion(x, n, alpha, method)
    raise ValueError(f"unknown method {method!r}; choose from {METHODS}")
