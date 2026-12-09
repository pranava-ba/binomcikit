"""Prevalence with an imperfect test: DiCiccio, Ritzwoller, Romano & Shaikh (2022)."""

import numpy as np
import pytest

from binomcikit.seroprevalence import (
    METHODS,
    constrained_mle,
    prevalence_estimate,
    seroprevalence_interval,
)

# Bendavid et al. (2020), Santa Clara County: survey, specificity, sensitivity samples
X = (50, 2, 103)
N = (3300, 401, 122)


def test_santa_clara_estimate():
    assert prevalence_estimate(X, N) == pytest.approx(0.0121, abs=5e-5)


def test_delta_table1():
    lo, hi = seroprevalence_interval(X, N, 0.05, "delta")
    assert (round(lo, 3), round(hi, 3)) == (0.003, 0.022)


def test_projection_table4_upper_end():
    # Table 4 prints [0.001, 0.028]; the upper end reproduces.  The lower end
    # does not follow from the stated Clopper-Pearson box (l1 < u2), see docs.
    lo, hi = seroprevalence_interval(X, N, 0.05, "projection")
    assert round(hi, 3) == 0.028
    assert lo == 0.0


@pytest.mark.parametrize("method", ["score", "phi"])
def test_table2_score_and_linear_statistics(method):
    lo, hi = seroprevalence_interval(X, N, 0.05, method)
    assert (round(lo, 3), round(hi, 3)) == (0.0, 0.020)


def test_likelihood_ratio_contains_estimate_and_is_close_to_score():
    lo, hi = seroprevalence_interval(X, N, 0.05, "lr")
    assert lo == 0.0
    assert 0.019 < hi < 0.022


def test_inversion_endpoint_is_a_root():
    from binomcikit import seroprevalence as S

    x, n = np.asarray(X, float), np.asarray(N, float)
    _, hi = seroprevalence_interval(X, N, 0.05, "score")
    p0 = S._restricted_mle(hi, x, n)
    pi_hat = prevalence_estimate(X, N)
    z = abs(pi_hat - hi) / np.sqrt(S._var_pi(p0, n))
    assert z == pytest.approx(1.959964, abs=1e-4)


def test_restricted_mle_satisfies_constraint():
    from binomcikit import seroprevalence as S

    p = S._restricted_mle(0.01, np.asarray(X, float), np.asarray(N, float))
    assert p[0] == pytest.approx(0.99 * p[1] + 0.01 * p[2])
    assert p[1] <= p[2]


def test_boundary_mle_pools_survey_with_specificity():
    # survey rate below the false-positive rate: MLE puts p1 = p2 and pi_hat = 0
    p = constrained_mle((1, 5, 90), (1000, 100, 100))
    assert p[0] == pytest.approx(p[1]) == pytest.approx(6 / 1100)
    assert p[2] == pytest.approx(0.9)
    assert prevalence_estimate((1, 5, 90), (1000, 100, 100)) == 0.0


def test_boundary_mle_upper():
    p = constrained_mle((99, 5, 90), (100, 100, 100))
    assert p[0] == pytest.approx(p[2]) == pytest.approx(189 / 200)
    assert prevalence_estimate((99, 5, 90), (100, 100, 100)) == 1.0


@pytest.mark.parametrize("method", METHODS)
def test_interval_is_ordered_inside_unit_interval(method):
    lo, hi = seroprevalence_interval((120, 3, 95), (1000, 300, 100), 0.05, method)
    assert 0.0 <= lo <= hi <= 1.0


@pytest.mark.parametrize("method", ["score", "phi", "lr"])
def test_wider_at_smaller_alpha(method):
    a = seroprevalence_interval((120, 3, 95), (1000, 300, 100), 0.10, method)
    b = seroprevalence_interval((120, 3, 95), (1000, 300, 100), 0.01, method)
    assert b[0] <= a[0] and a[1] <= b[1]


def test_perfect_test_reduces_to_binomial_wilson_like():
    # with an essentially perfect test the score interval is close to the Wilson interval
    from binomcikit import interval

    lo, hi = seroprevalence_interval((60, 0, 1000), (200, 100000, 1000), 0.05, "score")
    w = interval(60, 200, 0.05, "wilson")
    assert lo == pytest.approx(w[0], abs=0.01)
    assert hi == pytest.approx(w[1], abs=0.01)


def test_input_validation():
    with pytest.raises(ValueError):
        seroprevalence_interval((1, 2), (3, 4), 0.05)
    with pytest.raises(ValueError):
        seroprevalence_interval(X, N, 0.05, "nope")
    with pytest.raises(ValueError):
        seroprevalence_interval((5, 1, 2), (3, 4, 5), 0.05)
