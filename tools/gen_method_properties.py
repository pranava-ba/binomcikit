"""Measure structural properties of every deterministic interval method and print them.

Used to (re)generate the expected table in ``tests/test_method_properties.py`` and the page
``docs/methods/properties.md``.  Run: ``python tools/gen_method_properties.py``.

Properties, checked for all x = 0..n over n in NS and alpha in ALPHAS:

``finite``        every limit is a finite number
``in_range``      0 <= lower and upper <= 1
``ordered``       lower <= upper
``monotone``      lower and upper are non-decreasing in x
``contains_phat`` the interval contains x/n
``nested``        the interval for a smaller alpha contains the one for a larger alpha
"""

import sys
import warnings

import numpy as np

import binomcikit as bk

NS = (1, 2, 3, 5, 10, 25, 60)
ALPHAS = (0.01, 0.05, 0.1, 0.2)
CLASSIC = [
    "wald",
    "wilson",
    "agresti-coull",
    "arcsine",
    "logit",
    "waldt",
    "lr",
    "exact",
    "midp",
    "jeffreys",
    "blaker",
]
RANDOM_OR_SLOW = {"betting", "witting", "uniform-noise-wilson", "split-wilson"}
PROPS = ("finite", "in_range", "ordered", "monotone", "contains_phat", "nested")


def method_names():
    return CLASSIC + [m for m in bk.list_methods()["method"] if m not in RANDOM_OR_SLOW]


def measure(method):
    """Return (set of violated properties, list of (n, alpha) where limits() raised)."""
    bad, crashed = set(), []
    tables = {}
    for n in NS:
        for a in ALPHAS:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    lo, hi = bk.limits(n, a, method)
            except Exception:
                crashed.append((n, a))
                continue
            lo, hi = np.asarray(lo, float), np.asarray(hi, float)
            tables[(n, a)] = (lo, hi)
            if not (np.isfinite(lo).all() and np.isfinite(hi).all()):
                bad.add("finite")
                continue
            if (lo < -1e-12).any() or (hi > 1 + 1e-12).any():
                bad.add("in_range")
            if (lo > hi + 1e-12).any():
                bad.add("ordered")
            if (np.diff(lo) < -1e-9).any() or (np.diff(hi) < -1e-9).any():
                bad.add("monotone")
            ph = np.arange(n + 1) / n
            if ((lo > ph + 1e-9) | (hi < ph - 1e-9)).any():
                bad.add("contains_phat")
    for n in NS:
        for a1, a2 in zip(ALPHAS[:-1], ALPHAS[1:]):
            if (n, a1) in tables and (n, a2) in tables:
                (l1, h1), (l2, h2) = tables[(n, a1)], tables[(n, a2)]
                if (l1 > l2 + 1e-9).any() or (h1 < h2 - 1e-9).any():
                    bad.add("nested")
    return bad, crashed


def main():
    out = {}
    for m in method_names():
        bad, crashed = measure(m)
        out[m] = (sorted(bad), crashed)
    for m, (bad, crashed) in out.items():
        print(f"    {m!r}: {tuple(bad)!r},", f"# raises at {crashed[:2]}" if crashed else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
