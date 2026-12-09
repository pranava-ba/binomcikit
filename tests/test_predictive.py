"""PPV / NPV intervals: worked example of the CIfinder R package (breast-cancer data)."""

import numpy as np
import pytest

import binomcikit as bk
from binomcikit.predictive import METHODS, predictive_value_interval, ratio_interval

ARGS = (31, 34, 32, 44, 0.07)  # sensitivity 31/34, specificity 32/44, prevalence 7%

GOLDEN = {
    "gart-nam": ((0.1391548, 0.3049051), (0.9772641, 0.9975727)),
    "fieller": ((0.1430353, 0.3284463), (0.9807594, 1.0)),
    "delta": ((0.1217419, 0.2803468), (0.9811265, 1.0)),  # NPV upper 1.0007750 clipped to 1
}


@pytest.mark.parametrize("method", list(GOLDEN))
def test_cifinder_worked_example(method):
    r = predictive_value_interval(*ARGS, 0.05, method)
    ppv, npv = GOLDEN[method]
    assert r["ppv"][1:] == pytest.approx(ppv, abs=2e-6)
    assert r["npv"][1:] == pytest.approx(npv, abs=2e-6)


def test_point_estimates_are_bayes_rule():
    r = predictive_value_interval(*ARGS)
    se, sp, rho = 31 / 34, 32 / 44, 0.07
    assert r["ppv"][0] == pytest.approx(rho * se / (rho * se + (1 - rho) * (1 - sp)))
    assert r["npv"][0] == pytest.approx((1 - rho) * sp / ((1 - rho) * sp + rho * (1 - se)))


@pytest.mark.parametrize("method", METHODS)
def test_interval_contains_estimate_and_stays_in_unit_interval(method):
    for a in (ARGS, (20, 25, 60, 80, 0.2), (5, 10, 9, 10, 0.5)):
        r = predictive_value_interval(*a, 0.05, method)
        for est, lo, hi in r.values():
            assert 0 <= lo <= est <= hi <= 1


def test_mover_j_close_to_gart_nam():
    a = predictive_value_interval(*ARGS, 0.05, "mover-j")
    b = predictive_value_interval(*ARGS, 0.05, "gart-nam")
    for k in ("ppv", "npv"):
        assert a[k][1:] == pytest.approx(b[k][1:], abs=0.005)


def test_ratio_interval_inverts_the_score_statistic():
    from binomcikit.predictive import _scas_score

    lo, hi = ratio_interval(12, 44, 31, 34)
    assert _scas_score(lo, 12, 44, 31, 34) == pytest.approx(1.959964, abs=1e-6)
    assert _scas_score(hi, 12, 44, 31, 34) == pytest.approx(-1.959964, abs=1e-6)


def test_ratio_interval_edge_cases():
    assert ratio_interval(0, 10, 0, 10) == (0.0, np.inf)
    lo, hi = ratio_interval(0, 20, 10, 20)
    assert lo == 0.0 and 0 < hi < 1
    lo, hi = ratio_interval(10, 20, 0, 20)
    assert lo > 1 and hi == np.inf


def test_wider_at_smaller_alpha():
    a = predictive_value_interval(*ARGS, 0.10)
    b = predictive_value_interval(*ARGS, 0.01)
    assert b["ppv"][1] <= a["ppv"][1] and a["ppv"][2] <= b["ppv"][2]


def test_exported_and_validated():
    assert bk.predictive_value_interval is predictive_value_interval
    with pytest.raises(ValueError):
        predictive_value_interval(5, 3, 1, 2, 0.1)
    with pytest.raises(ValueError):
        predictive_value_interval(*ARGS, method="nope")
    with pytest.raises(ValueError):
        predictive_value_interval(31, 34, 32, 44, 1.5)
