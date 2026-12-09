"""Structural properties of every deterministic interval method, pinned.

``tools/gen_method_properties.py`` measures, for each method, which of six properties fail somewhere on
n in (1, 2, 3, 5, 10, 25, 60) and alpha in (0.01, 0.05, 0.1, 0.2).  Most failures are *mathematical* facts about
the method, documented in ``docs/methods/properties.md`` (the arcsine and Wald-type intervals are not monotone in x;
Jeffreys' interval excludes the sample proportion at x = 0 and n; ...).  Pinning the set means a regression (a new
violation) *and* an accidental fix (a changed method) both fail loudly and have to be recorded.
"""

import importlib.util
import pathlib

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "gen_method_properties",
    pathlib.Path(__file__).resolve().parent.parent / "tools" / "gen_method_properties.py",
)
gmp = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(gmp)

# method -> properties that fail somewhere on the grid (an absent method must satisfy all six)
VIOLATIONS = {
    "wald": (),
    "wilson": (),
    "agresti-coull": (),
    "arcsine": ("contains_phat", "monotone", "nested"),
    "logit": ("monotone",),
    "waldt": ("monotone",),
    "lr": (),
    "exact": (),
    "midp": (),
    "jeffreys": ("contains_phat",),
    "blaker": (),
    "pratt": (),
    "mean-pratt": (),
    "andersson-nerman": (),
    "guan": (),
    "wald-bs": (),
    "wilson-tuned": (),
    "agresti-coull-tuned": (),
    "logit-tuned": ("monotone",),
    "clopper-pearson-tuned": (),
    "cloglog": ("monotone",),
    "arcsine-shifted": (),
    "probit": (),
    "modified-wilson": (),
    "modified-jeffreys": (),
    "poisson": (),
    "freeman-tukey": (),
    "soc": ("monotone", "nested"),
    "hoeffding": (),
    "chernoff": (),
    "bernstein": (),
    "empirical-bernstein": (),
    "cressie-read": (),
    "lr-star": (),
    "sterne": (),
    "bsc": (),
    "admissible": (),
    "lco": (),
    "olc": (),
    "coverage-adjusted": (),
    "score-cc": (),
    "wald-i": ("monotone",),
    "wald-i-cc": ("monotone",),
    "wald-recentred": ("contains_phat", "monotone", "nested"),
    "wald-recentred-cc": ("monotone", "nested"),
    "analytic-percentile": ("monotone",),
    "analytic-percentile-cc": ("monotone",),
    "analytic-bcp": ("monotone",),
    "analytic-bcp-cc": (),
    "arcsine-anscombe": ("monotone", "nested"),
    "mixture": (),
    "normal-mixture": (),
}
# limits() raises (documented) for these (method -> n values)
RAISES = {"empirical-bernstein": {1}}


def test_every_method_is_covered():
    assert set(VIOLATIONS) == set(gmp.method_names())


@pytest.mark.parametrize("method", gmp.method_names())
def test_properties_match_the_recorded_table(method):
    bad, crashed = gmp.measure(method)
    assert tuple(sorted(bad)) == tuple(sorted(VIOLATIONS[method]))
    assert {n for n, _ in crashed} == RAISES.get(method, set())
