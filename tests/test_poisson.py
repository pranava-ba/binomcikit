"""Poisson-mean intervals: Garwood, mid-P, score, Jeffreys, LAC (Garthwaite et al. 2026) and Wang's admissible.

Golden data: Garthwaite, Elfadaly & Moustafa (2026, Statistica Neerlandica 80, e70034), Tables 1 and 2 (one-sided
97.5 % and 99.5 % limits u0, u5, u50, l5, l50 for five methods; average coverages; weighted average lengths) and
Wang, Yu & Zhang (2025, J. Appl. Stat. 52, 687-701), section 5 (admissible intervals at x = 0, 1, 1000, 1522).
"""

import os

import numpy as np
import pytest
from scipy import special, stats

import binomcikit as bk
from binomcikit import poisson as P

# (u0, u5, u50, l5, l50) of the one-sided limits; one-sided 97.5 % <-> two-sided alpha = 0.05
TABLE1 = {
    "garwood": (3.689, 11.668, 65.919, 1.623, 37.111),
    "mid-p": (2.996, 11.082, 65.387, 1.832, 37.510),
    "score": (3.841, 11.706, 65.912, 2.136, 37.929),
    "jeffreys": (2.512, 10.960, 65.350, 1.908, 37.542),
    "lac": (2.865, 11.014, 65.363, 1.878, 37.532),
}
TABLE2 = {  # one-sided 99.5 % <-> alpha = 0.01
    "garwood": (5.298, 14.150, 71.266, 1.078, 33.664),
    "mid-p": (4.605, 13.548, 70.725, 1.223, 34.033),
    "score": (6.635, 14.964, 71.831, 1.671, 34.804),
    "jeffreys": (3.940, 13.378, 70.676, 1.302, 34.073),
    "lac": (4.384, 13.450, 70.693, 1.274, 34.060),
}


@pytest.mark.parametrize("method", sorted(TABLE1))
@pytest.mark.parametrize("alpha,table", [(0.05, TABLE1), (0.01, TABLE2)])
def test_garthwaite_tables_1_and_2_limits(method, alpha, table):
    lo, hi = bk.poisson_limits(50, alpha, method)
    got = (hi[0], hi[5], hi[50], lo[5], lo[50])
    np.testing.assert_allclose(got, table[method], atol=6e-4)


# Table 1: average coverage of one-tail 97.5 % intervals over (u0, u5), (u5, u50), (0, l5), (l5, l50)
TABLE1_COVERAGE = {
    "garwood": (0.9860, 0.9801, 0.9880, 0.9806),
    "mid-p": (0.9769, 0.9754, 0.9790, 0.9756),
    "score": (0.9868, 0.9801, 0.9512, 0.9685),
    "jeffreys": (0.9716, 0.9748, 0.9709, 0.9747),
    "lac": (0.9750, 0.9750, 0.9750, 0.9750),
}


def _avg_upper(u, i0, i1):
    """Mean over (u[i0], u[i1]) of the one-sided coverage P(X >= i | t) on (u[i-1], u[i]]."""
    return sum(P._int_upper(i, u[i]) - P._int_upper(i, u[i - 1]) for i in range(i0 + 1, i1 + 1)) / (
        u[i1] - u[i0]
    )


def _avg_lower(l, i0, i1):
    """Mean over (l[i0], l[i1]) of the one-sided coverage P(X <= i | t) on [l[i], l[i+1])."""
    return sum(P._int_lower(i, l[i + 1]) - P._int_lower(i, l[i]) for i in range(i0, i1)) / (
        l[i1] - l[i0]
    )


@pytest.mark.parametrize("method", sorted(TABLE1_COVERAGE))
def test_garthwaite_table_1_average_coverages(method):
    lo, hi = bk.poisson_limits(50, 0.05, method)
    got = (_avg_upper(hi, 0, 5), _avg_upper(hi, 5, 50), _avg_lower(lo, 0, 5), _avg_lower(lo, 5, 50))
    np.testing.assert_allclose(got, TABLE1_COVERAGE[method], atol=6e-5)


def _weighted_length(method, alpha=0.05, eta=1.13, zeta=0.25, xmax=400):
    lo, hi = bk.poisson_limits(xmax, alpha, method)
    x = np.arange(xmax + 1)
    lp = (  # prior predictive of x for lambda ~ Gamma(eta, rate zeta): Garthwaite et al. eq. (15)
        -special.gammaln(x + 1) + eta * np.log(zeta) - (eta + x) * np.log(zeta + 1)
        + special.gammaln(eta + x) - special.gammaln(eta)
    )  # fmt: skip
    return float((np.exp(lp) * (hi - lo)).sum())


def test_garthwaite_table_1_weighted_average_lengths():
    """Printed: Garwood 8.753, mid-P 7.996, score 8.449, Jeffreys 7.734, LAC 7.877 (95 % two-sided).

    The paper's weights are Gamma(1.13, 0.25) with rounded parameters, which shifts every absolute value by about
    0.012; the ratios between methods -- the content of the comparison -- agree to 2e-4.
    """
    printed = {"garwood": 8.753, "mid-p": 7.996, "score": 8.449, "jeffreys": 7.734, "lac": 7.877}
    got = {m: _weighted_length(m) for m in printed}
    for m in printed:
        assert got[m] == pytest.approx(printed[m], abs=0.02)
        assert got[m] / got["garwood"] == pytest.approx(
            printed[m] / printed["garwood"], abs=3e-4
        ), m
    assert (
        min(got, key=got.get) == "jeffreys"
        and got["lac"] < got["mid-p"] < got["score"] < got["garwood"]
    )


@pytest.mark.parametrize("alpha", [0.01, 0.05, 0.10])
def test_lac_average_coverage_between_every_pair_of_spikes_is_exactly_nominal(alpha):
    lo, hi = bk.poisson_limits(60, alpha, "lac")
    a = alpha / 2
    for i in range(1, 61):  # upper tail: coverage P(X >= i) on (u[i-1], u[i]]
        avg = (P._int_upper(i, hi[i]) - P._int_upper(i, hi[i - 1])) / (hi[i] - hi[i - 1])
        assert avg == pytest.approx(1 - a, abs=1e-9), ("upper", i)
    for i in range(60):  # lower tail: coverage P(X <= i) on [l[i], l[i+1])
        avg = (P._int_lower(i, lo[i + 1]) - P._int_lower(i, lo[i])) / (lo[i + 1] - lo[i])
        assert avg == pytest.approx(1 - a, abs=1e-9), ("lower", i)
    assert (np.diff(lo) > 0).all() and (np.diff(hi) > 0).all()


def test_closed_forms_and_known_values():
    lo, hi = bk.poisson_limits(3, 0.05, "garwood")
    assert hi[0] == pytest.approx(-np.log(0.025)) and lo[0] == 0  # the zero-count bound 3.689
    assert hi[3] == pytest.approx(0.5 * stats.chi2.ppf(0.975, 8)) and lo[3] == pytest.approx(
        0.5 * stats.chi2.ppf(0.025, 6)
    )
    # Wang, Yu & Zhang Example 5.1: Garwood interval for 1522 earthquakes (the paper prints 1600.4316; the exact
    # chi-square value is 1600.43154, which rounds to ...4315, hence the tolerance)
    assert bk.poisson_interval(1522, 0.05, "garwood") == pytest.approx(
        (1446.4878, 1600.4316), abs=1e-4
    )
    # per year (11 years): [131.4989, 145.4219] for the admissible interval; checked below under the slow flag
    assert bk.poisson_interval(0, 0.05, "mid-p")[1] == pytest.approx(
        -np.log(0.05), abs=1e-9
    )  # 2 a = alpha


def test_wang_admissible_poisson_small_x():
    lo, hi = bk.poisson_limits(1, 0.05, "admissible")
    assert (lo[0], hi[0]) == pytest.approx((0.0, 3.4539), abs=1.001e-4)  # Garwood [0, 3.6889]
    assert (lo[1], hi[1]) == pytest.approx(
        (0.0512, 5.4912), abs=1.001e-4
    )  # Garwood [0.0253, 5.5717]
    g_lo, g_hi = bk.poisson_limits(1, 0.05, "garwood")
    assert g_hi[0] == pytest.approx(3.6889, abs=1e-4) and g_lo[1] == pytest.approx(0.0253, abs=1e-4)


def _cover(lo, hi, lam):
    x = np.arange(lo.size)
    return float((stats.poisson.pmf(x, lam) * ((lo <= lam) & (lam <= hi))).sum())


@pytest.mark.parametrize("alpha", [0.05, 0.10])
def test_admissible_is_exact_monotone_a_subset_of_garwood_and_tight(alpha):
    x_max = 40
    lo, hi = bk.poisson_limits(x_max, alpha, "admissible")
    glo, ghi = bk.poisson_limits(x_max, alpha, "garwood")
    assert (lo >= glo - 1e-9).all() and (hi <= ghi + 1e-9).all()
    assert (np.diff(lo) >= -1e-12).all() and (np.diff(hi) >= -1e-12).all()
    # the interval only holds for x <= x_max (Garwood above it): extend with Garwood for the coverage check
    big = x_max + 80
    elo, ehi = (
        np.concatenate([a, b[x_max + 1 : big + 1]])
        for a, b in (
            (lo, bk.poisson_limits(big, alpha, "garwood")[0]),
            (hi, bk.poisson_limits(big, alpha, "garwood")[1]),
        )
    )
    eps = 1e-8
    pts = [*(elo[elo > 2 * eps] - eps), *(ehi + eps)]
    pts += list(np.linspace(0.01, 80, 4001))
    worst = min(_cover(elo, ehi, p) for p in pts if p < 70)
    assert worst >= 1 - alpha - 1e-6
    # tightness: raising any lower limit (or lowering any upper limit) by 1e-6 loses exactness or monotonicity
    for j in range(1, 31):
        for which in ("lo", "hi"):
            Lj, Uj = elo.copy(), ehi.copy()
            if which == "lo":
                Lj[j] += 1e-6
            else:
                Uj[j] -= 1e-6
            if np.any(np.diff(Lj) < 0) or np.any(np.diff(Uj) < 0) or np.any(Uj < Lj):
                continue
            eps = 1e-8
            pts2 = [*(Lj[Lj > 2 * eps] - eps), *(Uj + eps)]
            assert min(_cover(Lj, Uj, p) for p in pts2 if p < 70) < 1 - alpha - 1e-9, (which, j)


@pytest.mark.skipif(not os.environ.get("BINOMCIKIT_SLOW"), reason="~50 s; set BINOMCIKIT_SLOW=1")
def test_wang_et_al_2025_x_1000_and_1522_earthquakes():
    lo, hi = bk.poisson_limits(1000, 0.05, "admissible")
    assert (lo[1000], hi[1000]) == pytest.approx((938.9730, 1063.1255), abs=2e-4)
    lo, hi = bk.poisson_limits(1522, 0.05, "admissible")
    assert (lo[1522], hi[1522]) == pytest.approx((1446.4878, 1599.6406), abs=2e-4)
    assert (lo[1522] / 11, hi[1522] / 11) == pytest.approx((131.4989, 145.4219), abs=2e-4)


def test_api_aliases_and_errors():
    assert bk.poisson_interval(7, 0.05, "exact") == bk.poisson_interval(7, 0.05, "garwood")
    assert bk.poisson_interval(7, 0.05, "midp") == bk.poisson_interval(7, 0.05, "mid-p")
    lo, hi = bk.poisson_limits(12, 0.05, "lac")
    assert bk.poisson_interval(9, 0.05, "lac") == pytest.approx((lo[9], hi[9]))
    for bad in (dict(x=-1), dict(x=2.5)):
        with pytest.raises(ValueError):
            bk.poisson_interval(bad["x"], 0.05)
    with pytest.raises(ValueError):
        bk.poisson_limits(5, 1.5)
    with pytest.raises(ValueError):
        bk.poisson_limits(5, 0.05, "wald")
