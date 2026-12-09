"""Two paired proportions: tests and intervals for a 2 x 2 table of paired binary outcomes.

Two paired proportions arise whenever the *same* subjects (or items) are measured twice: before and after a
treatment, or two diagnostic tests (or two models) scored on the same test set. The data are the 2 x 2 table

=================  ===========  ===========
\\                  second ok    second fail
=================  ===========  ===========
first ok           ``n11``      ``n12``
first fail         ``n21``      ``n22``
=================  ===========  ===========

and the question is whether the two success probabilities are equal, ``p1. = p.1``, equivalently
``p12 = p21``: only the **discordant** pairs ``n12`` and ``n21`` carry information about the difference, but
*how much* depends on the method.

:func:`paired_test` implements the 19 methods of Roldan-Nofuentes, Sheth & Vera-Vera (2024, *Mathematics* 12,
190, section 2) that are fully specified there: conditional exact and mid-P tests, the McNemar family (with
Edwards', Bennett-Underwood's, three continuity corrections and Haber's), Wald and May-Johnson's modified
Wald, the likelihood-ratio test, Suissa-Shuster's unconditional exact test, Lu's unconditional and revised
McNemar and likelihood-ratio tests, and Lui's relative-risk test. :func:`paired_tests` runs them all.
:func:`paired_diff_interval` gives an interval for ``p12 - p21`` and :func:`paired_odds_interval` an exact
conditional interval for ``p12 / p21``; :func:`paired_table` builds the table from two outcome vectors.

Not implemented: the paper's odds-ratio-of-discordant (``ODT``) and marginal-odds (``ODMT``) tests and their
continuity-corrected variants. Their printed variance formulas cannot be reconciled with the paper's own worked
example (the printed ``ODMT`` formula gives 1.26 where the paper reports 4.191; it omits a factor
``(1 - 2 p*)^2`` that the delta method requires, and even with it the example comes out at 4.209), and the paper
itself finds ``ODT`` badly liberal.
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy import optimize, stats

from ._preview import preview

__all__ = [
    "paired_table",
    "paired_test",
    "paired_tests",
    "paired_diff_interval",
    "paired_odds_interval",
    "PAIRED_METHODS",
]


class PairedTest(NamedTuple):
    """Result of :func:`paired_test`."""

    method: str
    statistic: (
        float  # chi-square (1 df) for the approximate tests; the observed n12 for the exact tests
    )
    p_value: float


@preview
def paired_table(first, second):
    """The 2 x 2 table ``(n11, n12, n21, n22)`` from two paired outcome vectors.

    ``first`` and ``second`` are equal-length sequences of success indicators (booleans, 0/1, or anything
    truthy), e.g. "model A answered item i correctly" and "model B answered item i correctly".
    ``n12`` counts items the first got right and the second wrong, ``n21`` the reverse.

    >>> paired_table([1, 1, 0, 1, 0], [1, 0, 0, 1, 1])
    (2, 1, 1, 1)
    """
    a = np.asarray(first, dtype=bool)
    b = np.asarray(second, dtype=bool)
    if a.shape != b.shape or a.ndim != 1:
        raise ValueError("'first' and 'second' have to be one-dimensional and the same length")
    return int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum()), int((~a & ~b).sum())


def _counts(n11, n12, n21, n22):
    vals = []
    for name, v in (("n11", n11), ("n12", n12), ("n21", n21), ("n22", n22)):
        if int(v) != v or v < 0:
            raise ValueError(f"'{name}' has to be a non-negative integer")
        vals.append(int(v))
    if sum(vals) == 0:
        raise ValueError("the table is empty")
    return tuple(vals)


def _xlogy(x, y):
    """``x log y`` with the convention ``0 log 0 = 0``."""
    return 0.0 if x == 0 else float(x) * float(np.log(y))


# ----------------------------------------------------------------------------------- the statistics
def _chi2_stat(key, n11, n12, n21, n22):
    n, d, m = n11 + n12 + n21 + n22, n12 - n21, n12 + n21
    if m == 0:
        return 0.0
    if key == "mcnemar":
        return d**2 / m
    if key == "mcnemar-edwards":
        return max(abs(d) - 1, 0) ** 2 / m
    if key == "mcnemar-cc":
        return max(abs(d) - 0.5, 0) ** 2 / m
    if key == "mcnemar-cc-0.25":
        return max(abs(d) - 0.25, 0) ** 2 / m
    if key == "mcnemar-cc-0.125":
        return max(abs(d) - 0.125, 0) ** 2 / m
    if key == "mcnemar-modified":
        return d**2 / (m + 1)
    if key == "wald":
        return n * d**2 / (4 * n12 * n21 + (n11 + n22) * m)
    if key == "wald-modified":
        return d**2 / (m + 1 - d**2 / n)
    if key == "lr":
        return 2 * _xlogy(n12, 2 * n12 / m) + 2 * _xlogy(n21, 2 * n21 / m)
    if key == "unconditional-mcnemar":
        return n * d**2 / (m * (n + n11 + n22))
    if key == "unconditional-lr":
        return (
            _xlogy(n12, 2 * n12 / m)
            + _xlogy(n21, 2 * n21 / m)
            + _xlogy(n - n12, 2 * (n - n12) / (2 * n - m))
            + _xlogy(n - n21, 2 * (n - n21) / (2 * n - m))
        )
    if key == "revised-mcnemar":
        return n * d**2 / ((m + 2 * n11) * (m + 2 * n22))
    if key == "revised-mcnemar-cc":
        return n * max(abs(d) - 1, 0) ** 2 / ((m + 2 * n11) * (m + 2 * n22))
    if key == "haber":
        return max(abs(d) / np.sqrt(m) - 2 * np.sqrt(n) / (0.9 * (n + 1) ** 2), 0.0) ** 2
    if key == "rr":
        n1_, n_1 = n11 + n12, n11 + n21
        if d == 0:
            return 0.0
        if n1_ == 0 or n_1 == 0:
            return float("nan")
        ps, pss = (n1_ + n_1) / (2 * n), m / (2 * n)
        var = 2 * (1 - ps) / (n * ps) - 2 * (n11 / n * n22 / n - pss**2) / (n * ps**2)
        return float(np.log(n1_ / n_1) ** 2 / var)
    raise KeyError(key)


def _exact_p(key, n11, n12, n21, n22):
    m, lo = n12 + n21, min(n12, n21)
    if m == 0:
        return 1.0, float(n12)
    two_sided = min(1.0, 2 * stats.binom.cdf(lo, m, 0.5))
    if key == "exact":
        return two_sided, float(n12)
    # mid-P: remove the probability of the observed (smaller) count; at n12 = n21 this is 1 - P(X = n12)
    return float(2 * stats.binom.cdf(lo, m, 0.5) - stats.binom.pmf(lo, m, 0.5)), float(n12)


def _unconditional_exact_p(n11, n12, n21, n22):
    """Suissa & Shuster's exact unconditional test (McNemar ordering); ``2 sup_delta P(reject)``."""
    n = n11 + n12 + n21 + n22
    m_obs, d_obs = n12 + n21, n12 - n21
    if m_obs == 0:
        return 1.0
    z_obs = abs(d_obs) / np.sqrt(m_obs)
    a, b = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
    m = a + b
    ok = m <= n
    with np.errstate(invalid="ignore", divide="ignore"):
        z = np.where(m > 0, (a - b) / np.sqrt(np.where(m > 0, m, 1)), 0.0)
    region = ok & (z >= z_obs - 1e-12)  # one tail; the two-sided p-value doubles it
    ai, bi = a[region], b[region]
    from scipy.special import gammaln

    logc = gammaln(n + 1) - gammaln(ai + 1) - gammaln(bi + 1) - gammaln(n - ai - bi + 1)
    mi = ai + bi

    def prob(delta):
        delta = np.asarray(delta, dtype=float)[:, None]
        with np.errstate(divide="ignore", invalid="ignore"):
            lp = (
                logc[None, :]
                + mi[None, :] * np.log(delta / 2)
                + (n - mi)[None, :] * np.log1p(-delta)
            )
        return np.exp(lp).sum(axis=1)

    grid = np.linspace(1e-4, 1 - 1e-4, 600)
    vals = prob(grid)
    k = int(vals.argmax())
    for _ in range(3):  # refine around the maximum
        fine = np.linspace(grid[max(k - 1, 0)], grid[min(k + 1, grid.size - 1)], 200)
        fv = prob(fine)
        j = int(fv.argmax())
        grid, vals, k = fine, fv, j
    return float(min(1.0, 2 * vals.max()))


_CHI2 = (
    "mcnemar", "mcnemar-edwards", "mcnemar-cc", "mcnemar-cc-0.25", "mcnemar-cc-0.125", "mcnemar-modified",
    "wald", "wald-modified", "lr", "unconditional-mcnemar", "unconditional-lr", "revised-mcnemar",
    "revised-mcnemar-cc", "haber", "rr",
)  # fmt: skip
PAIRED_METHODS = ("exact", "mid-p", *_CHI2, "unconditional-exact")
_ALIASES = {
    "cet": "exact", "conditional-exact": "exact", "binomial": "exact", "midp": "mid-p", "mt": "mcnemar",
    "yates": "mcnemar-edwards", "edwards": "mcnemar-edwards", "irony": "mcnemar-edwards", "it": "mcnemar-edwards",
    "mtycc": "mcnemar-edwards", "mmt": "mcnemar-modified", "bennett-underwood": "mcnemar-modified",
    "wt": "wald", "mwt": "wald-modified", "may-johnson": "wald-modified", "lrt": "lr", "likelihood-ratio": "lr",
    "uet": "unconditional-exact", "suissa-shuster": "unconditional-exact", "umt": "unconditional-mcnemar",
    "lu": "unconditional-mcnemar", "ulrt": "unconditional-lr", "nmt": "revised-mcnemar",
    "nmtcc": "revised-mcnemar-cc", "ht": "haber", "rrt": "rr", "lui": "rr",
}  # fmt: skip


def _method(method):
    key = str(method).lower().strip()
    key = _ALIASES.get(key, key)
    if key not in PAIRED_METHODS:
        raise ValueError(f"unknown method {method!r}; choose from {list(PAIRED_METHODS)}")
    return key


@preview
def paired_test(n11, n12, n21, n22, method="mid-p"):
    """Test ``H0: p1. = p.1`` (equal success probabilities) for a paired 2 x 2 table.

    Parameters
    ----------
    n11, n12, n21, n22 : int
        The table: both succeed, only the first, only the second, neither (see :func:`paired_table`).
    method : str, default "mid-p"
        One of :data:`PAIRED_METHODS` (``"exact"`` / ``"mid-p"`` / ``"mcnemar"`` / ``"wald"`` / ``"lr"`` / ...)
        or the paper's abbreviations (``"CET"``, ``"MT"``, ``"WT"``, ``"LRT"``, ``"UET"``, ...).
        Roldan-Nofuentes et al. find that the Wald, likelihood-ratio and relative-risk tests (``"rr"``) can be
        used at any sample size, and McNemar and the modified Wald test when it is large; May & Johnson and
        Fagerland et al. recommend mid-P and McNemar. The exact tests are conservative.

    Returns
    -------
    PairedTest
        ``(method, statistic, p_value)``; the statistic is chi-square on 1 df for the approximate tests and
        the observed ``n12`` for the exact ones. Two-sided.

    Examples
    --------
    >>> import binomcikit as bk
    >>> r = bk.paired_test(152, 17, 7, 36, "mcnemar")        # dobutamine vs scintigraphy sensitivities
    >>> round(r.statistic, 3), round(r.p_value, 3)
    (4.167, 0.041)
    """
    cells = _counts(n11, n12, n21, n22)
    key = _method(method)
    if key in ("exact", "mid-p"):
        p, stat = _exact_p(key, *cells)
    elif key == "unconditional-exact":
        p, stat = _unconditional_exact_p(*cells), float(cells[1])
    else:
        stat = _chi2_stat(key, *cells)
        p = float(stats.chi2.sf(stat, 1)) if np.isfinite(stat) else float("nan")
    return PairedTest(key, float(stat), float(p))


@preview
def paired_tests(n11, n12, n21, n22, include_unconditional_exact=None):
    """Every implemented paired test on one table, as a ``DataFrame`` (``method``, ``statistic``, ``p_value``).

    The unconditional exact test enumerates ``O(n^2)`` tables over a grid of the nuisance parameter and is
    included by default only for ``n <= 150`` (override with ``include_unconditional_exact``).
    """
    cells = _counts(n11, n12, n21, n22)
    if include_unconditional_exact is None:
        include_unconditional_exact = sum(cells) <= 150
    rows = [
        paired_test(*cells, m)
        for m in PAIRED_METHODS
        if m != "unconditional-exact" or include_unconditional_exact
    ]
    return pd.DataFrame(rows, columns=PairedTest._fields)


# ------------------------------------------------------------------------------------- intervals
def _restricted_p21(n11, n12, n21, n22, delta):
    """Maximum-likelihood ``p21`` under ``p12 - p21 = delta`` (the profile over ``p11 : p22`` is closed-form)."""
    rest = n11 + n22

    def score(p21):  # derivative of the profile log-likelihood
        s = 0.0
        if n12:
            s += n12 / (p21 + delta)
        if n21:
            s += n21 / p21
        if rest:
            s -= 2 * rest / (1 - 2 * p21 - delta)
        return s

    lo = max(0.0, -delta) + 1e-14
    hi = (1 - delta) / 2 - 1e-14
    if lo >= hi:
        return max(lo, hi)
    if n12 + n21 == 0:
        return lo
    if rest == 0:
        return hi
    try:
        return float(optimize.brentq(score, lo, hi, xtol=1e-14))
    except ValueError:  # the maximum sits on a boundary
        return lo if score(lo) < 0 else hi


def _score_z(n11, n12, n21, n22, delta):
    n = n11 + n12 + n21 + n22
    p21 = _restricted_p21(n11, n12, n21, n22, delta)
    var = (2 * p21 + delta - delta**2) / n
    num = (n12 - n21) / n - delta
    if var <= 0:
        return float(np.sign(num) * np.inf)
    return num / np.sqrt(var)


@preview
def paired_diff_interval(n11, n12, n21, n22, alpha=0.05, method="score"):
    """Confidence interval for the difference ``p12 - p21 = p1. - p.1`` of two paired proportions.

    Parameters
    ----------
    method : {"score", "wald"}
        ``"wald"``: ``d +/- z sqrt(Var)`` with ``d = (n12 - n21) / n`` and the Wald variance of Roldan-Nofuentes et
        al. ``[n12 (n - n12) + n21 (n - n21) + 2 n12 n21] / n^3`` -- simple and often liberal. ``"score"``
        inverts the score test of ``H0: p12 - p21 = delta`` with the variance
        ``(2 p~21 + delta - delta^2) / n`` at the restricted maximum-likelihood estimate ``p~21`` (the construction
        of Tango 1998). At ``delta = 0`` the score test *is* McNemar's test, so the interval excludes 0 exactly
        when :func:`paired_test` (``"mcnemar"``) rejects. The limits are clipped to ``[-1, 1]``.

    Returns
    -------
    tuple of float
        ``(lower, upper)``.
    """
    cells = _counts(n11, n12, n21, n22)
    if not 0 < alpha < 1:
        raise ValueError("'alpha' has to be strictly between 0 and 1")
    n11, n12, n21, n22 = cells
    n = sum(cells)
    z = float(stats.norm.isf(alpha / 2))
    d = (n12 - n21) / n
    key = str(method).lower().strip()
    if key == "wald":
        var = (n12 * (n - n12) + n21 * (n - n21) + 2 * n12 * n21) / n**3
        h = z * np.sqrt(var)
        return max(d - h, -1.0), min(d + h, 1.0)
    if key != "score":
        raise ValueError("'method' has to be 'score' or 'wald'")

    def z_at(delta):
        return _score_z(n11, n12, n21, n22, delta)

    # the score statistic decreases in delta and is 0 at the estimate: the upper limit solves Z = -z above it,
    # the lower limit solves Z = +z below it (and a limit that the statistic never reaches sits at +/- 1)
    eps = 1e-9
    upper, lower = 1.0, -1.0
    if z_at(1.0 - eps) + z < 0:
        upper = float(optimize.brentq(lambda t: z_at(t) + z, d, 1.0 - eps, xtol=1e-13))
    if z_at(-1.0 + eps) - z > 0:
        lower = float(optimize.brentq(lambda t: z_at(t) - z, -1.0 + eps, d, xtol=1e-13))
    return max(lower, -1.0), min(upper, 1.0)


@preview
def paired_odds_interval(n12, n21, alpha=0.05):
    """Exact conditional interval for the odds ``p12 / p21`` of the two kinds of discordant pair.

    Conditional on ``n' = n12 + n21`` the count ``n12`` is ``Binomial(n', theta)`` with ``theta = p12 / (p12 + p21)``;
    the Clopper-Pearson interval for ``theta`` maps to ``theta / (1 - theta)``. It contains 1 exactly when the
    conditional exact test (``"exact"``) does not reject. Returns ``(lower, upper)``; ``upper`` is ``inf`` when
    ``n21 = 0``.
    """
    for name, v in (("n12", n12), ("n21", n21)):
        if int(v) != v or v < 0:
            raise ValueError(f"'{name}' has to be a non-negative integer")
    m = int(n12 + n21)
    if m == 0:
        raise ValueError("no discordant pairs")
    lo = 0.0 if n12 == 0 else float(stats.beta.ppf(alpha / 2, n12, m - n12 + 1))
    hi = 1.0 if n12 == m else float(stats.beta.ppf(1 - alpha / 2, n12 + 1, m - n12))
    return lo / (1 - lo), (np.inf if hi >= 1.0 else hi / (1 - hi))
