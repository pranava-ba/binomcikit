"""Golden tests against the primary sources in ``research/``.

Every number was read from the page image of the cited table (not from OCR text) and the method is
compared with it at the table's own printed precision. Where a published value disagrees with the
method, the test says so and asserts the independently derived value instead, with the reason.

* Vollset (1993), Stat. Med. 12, Table I          * Newcombe (1998), Stat. Med. 17, 857-872, Table I
* Brown, Cai & DasGupta (2001), Stat. Sci., Table 4  * Miettinen & Nurminen (1985), Examples 1-4
* Fagerland, Lydersen & Laake (2011), Table 3       * Blaker (2000), Can. J. Stat., Table 1
* Sterne (1954), Biometrika 41, p. 277              * Casella (1986), Can. J. Stat., Table 1
"""

import math
import re

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk

# ============================================================================== Vollset (1993) Table I
# 95% limits for x = 5 at n = 10, 100, 1000 (distance from the boundary 5). (lower, upper) per column.
VOLLSET = {
    "wald": [(0.1901, 0.8099), (0.0073, 0.0927), (0.0006, 0.0094)],
    "wald-i-cc": [(0.1401, 0.8599), (0.0023, 0.0977), (0.0001, 0.0099)],
    "logit": [(0.2245, 0.7755), (0.0210, 0.1145), (0.0021, 0.0120)],
    "wilson": [(0.2366, 0.7634), (0.0215, 0.1118), (0.0021, 0.0117)],
    "score-cc": [(0.2014, 0.7986), (0.0186, 0.1183), (0.0018, 0.0123)],
    "lr": [(0.2176, 0.7824), (0.0182, 0.1044), (0.0018, 0.0107)],
    "mid-p": [(0.2120, 0.7880), (0.0185, 0.1073), (0.0018, 0.0110)],
    "pratt": [(0.1863, 0.8137), (0.0163, 0.1128), (0.0016, 0.0116)],
    "clopper-pearson": [(0.1871, 0.8129), (0.0164, 0.1128), (0.0016, 0.0116)],
    "wald-bs": [(0.0036, 0.9964), (0.0013, 0.0987), (0.0001, 0.0099)],
    "mean-pratt": [(0.2240, 0.7760), (0.0193, 0.1060), (0.0019, 0.0109)],
}
VOLLSET_CASES = [(10, 5), (100, 5), (1000, 5)]


@pytest.mark.parametrize("method", sorted(VOLLSET))
def test_vollset_table1(method):
    for (n, x), (lo, hi) in zip(VOLLSET_CASES, VOLLSET[method]):
        got = bk.interval(x, n, 0.05, method)
        assert got == pytest.approx((lo, hi), abs=5.5e-5), (method, n, got)


def test_vollset_table1_logit_wald_with_half_added_is_logit_with_h_half():
    """Vollset's WLB (Rubin-Schenker): logit Wald after adding 1/2 to successes and failures."""
    printed = [(0.2347, 0.7653), (0.0238, 0.1197), (0.0024, 0.0126)]
    for (n, x), want in zip(VOLLSET_CASES, printed):
        assert bk.interval(x, n, 0.05, "logit", h=0.5) == pytest.approx(want, abs=5.5e-5)


def test_vollset_table1_arcsine_row_has_one_misprint():
    """The printed n = 10 interval 0.2097-0.7904 is not symmetric about 0.5, which the arcsine interval must be.

    So the printed 0.2097 is one unit high in the fourth decimal (the formula gives 0.20957); the other five
    cells agree to rounding.
    """
    printed = [(0.2097, 0.7904), (0.0162, 0.1011), (0.0016, 0.0103)]
    for (n, x), (lo, hi) in zip(VOLLSET_CASES, printed):
        got = bk.interval(x, n, 0.05, "arcsine")
        assert got[1] == pytest.approx(hi, abs=5.5e-5)
        assert got[0] == pytest.approx(lo, abs=1.5e-4)
    lo10, hi10 = bk.interval(5, 10, 0.05, "arcsine")
    assert lo10 + hi10 == pytest.approx(1.0, abs=1e-12)


def test_pratt_lower_limit_is_the_mirror_of_the_upper_limit_as_vollset_defines_it():
    """Vollset: 'the lower Pratt limit may be found from P_l(x) = 1 - P_u(n - x)'."""
    for n in (7, 20, 60):
        for x in range(1, n):
            assert bk.interval(x, n, 0.05, "pratt")[0] == pytest.approx(
                1 - bk.interval(n - x, n, 0.05, "pratt")[1], abs=1e-12
            )


def test_pratt_upper_limit_is_the_printed_formula():
    """Vollset's upper Pratt limit, typed out independently of the implementation."""
    z = stats.norm.ppf(0.975)
    for n, x in [(10, 5), (20, 3), (50, 10)]:
        a = (x + 1) / (n - x)
        b = (
            81 * (x + 1) * (n - x)
            - 9 * n
            - 8
            - 3 * z * math.sqrt(9 * (x + 1) * (n - x) * (9 * n + 5 - z * z) + n + 1)
        )
        d = 81 * (x + 1) ** 2 - 9 * (x + 1) * (2 + z * z) + 1
        assert bk.interval(x, n, 0.05, "pratt")[1] == pytest.approx(
            1 / (1 + a * a * (b / d) ** 3), abs=1e-12
        )


def test_mean_pratt_averages_neighbouring_pratt_limits():
    """Vollset: MP_l(x) = {P_l(x) + P_l(x+1)}/2 and MP_u(x) = {P_u(x) + P_u(x-1)}/2."""
    n = 30
    P = {x: bk.interval(x, n, 0.05, "pratt") for x in range(n + 1)}
    for x in range(1, n):
        lo, hi = bk.interval(x, n, 0.05, "mean-pratt")
        assert lo == pytest.approx((P[x][0] + P[x + 1][0]) / 2, abs=1e-12)
        assert hi == pytest.approx((P[x][1] + P[x - 1][1]) / 2, abs=1e-12)


def test_mean_pratt_boundary_rows():
    n = 12
    lo0, hi0 = bk.interval(0, n, 0.05, "mean-pratt")
    lon, hin = bk.interval(n, n, 0.05, "mean-pratt")
    exact_upper0 = 1 - 0.025 ** (1 / n)
    assert lo0 == 0.0 and hin == 1.0
    assert hi0 == pytest.approx(exact_upper0, abs=1e-12) and lon == pytest.approx(
        1 - exact_upper0, abs=1e-12
    )


def test_mean_pratt_is_registered():
    assert "mean-pratt" in set(bk.list_methods()["method"])


# ====================================================================== Newcombe (1998) Table I (single p)
# 95% intervals for 81/263, 15/148, 0/20, 1/29 by his seven methods. None = printed as '<0.0000*' (outside [0, 1]).
NEWCOMBE = {
    (81, 263): {
        1: (0.2522, 0.3638),
        2: (0.2503, 0.3657),
        3: (0.2553, 0.3662),
        4: (0.2535, 0.3682),
        5: (0.2527, 0.3676),
        6: (0.2544, 0.3658),
        7: (0.2542, 0.3655),
    },
    (15, 148): {
        1: (0.0527, 0.1500),
        2: (0.0494, 0.1534),
        3: (0.0624, 0.1605),
        4: (0.0598, 0.1644),
        5: (0.0578, 0.1617),
        6: (0.0601, 0.1581),
        7: (0.0596, 0.1567),
    },
    (0, 20): {
        1: (0.0, 0.0),
        2: (None, 0.0250),
        3: (0.0, 0.1611),
        4: (0.0, 0.2005),
        5: (0.0, 0.1684),
        6: (0.0, 0.1391),
        7: (0.0, 0.0916),
    },
    (1, 29): {
        1: (None, 0.1009),
        2: (None, 0.1181),
        3: (0.0061, 0.1718),
        4: (0.0018, 0.1963),
        5: (0.0009, 0.1776),
        6: (0.0017, 0.1585),
        7: (0.0020, 0.1432),
    },
}


def _newcombe_method(k, x, n):
    if k == 2:  # Wald with the 1/(2n) continuity correction (no exact boundary rows)
        r = bk.cicwdx(x, n, 0.05, c=1 / (2 * n)).iloc[0]
        return float(r["LCWx"]), float(r["UCWx"])
    name = {1: "wald", 3: "wilson", 4: "score-cc", 5: "clopper-pearson", 6: "mid-p", 7: "lr"}[k]
    return bk.interval(x, n, 0.05, name)


@pytest.mark.parametrize("data", sorted(NEWCOMBE))
def test_newcombe_1998_table1(data):
    x, n = data
    for k, (lo, hi) in NEWCOMBE[data].items():
        got = _newcombe_method(k, x, n)
        assert got[1] == pytest.approx(hi, abs=5.5e-5), (k, data)
        if lo is None:  # printed '<0.0000*': the directly calculated limit is below zero
            assert got[0] <= 1e-12, (k, data)
        else:
            assert got[0] == pytest.approx(lo, abs=5.5e-5), (k, data)


# ======================================================== Brown, Cai & DasGupta (2001) Table 4 (modified Wilson)
BCD_LAMBDA = {0.10: (0.105, 0.532, 1.102), 0.05: (0.051, 0.355, 0.818), 0.01: (0.010, 0.149, 0.436)}


@pytest.mark.parametrize("alpha", sorted(BCD_LAMBDA))
def test_bcd_table4_lambda_values_give_the_modified_wilson_boundary_limits(alpha):
    """For 1 <= x <= x*, the lower limit is lambda_x / n; the upper limit is the mirror image (the 'symmetric prescription')."""
    for n, xs in ((30, (1, 2)), (80, (1, 2, 3))):
        for x in xs:
            lo, _ = bk.interval(x, n, alpha, "modified-wilson")
            assert lo * n == pytest.approx(BCD_LAMBDA[alpha][x - 1], abs=6e-4)
            _, hi_mirror = bk.interval(n - x, n, alpha, "modified-wilson")
            assert 1 - hi_mirror == pytest.approx(lo, abs=1e-12)


# ===================================================== Miettinen & Nurminen (1985): worked examples 1-4
def test_miettinen_nurminen_example1_single_rate_0_of_10():
    """Wilson 0.00-0.28, mid-P upper 0.26, likelihood-ratio upper 0.17 (printed to two decimals)."""
    assert round(bk.interval(0, 10, 0.05, "wilson")[1], 2) == 0.28
    assert round(bk.interval(0, 10, 0.05, "mid-p")[1], 2) == 0.26
    assert round(bk.interval(0, 10, 0.05, "lr")[1], 2) == 0.17


def test_miettinen_nurminen_examples3_and_4_rate_difference():
    lo, hi = bk.diff_interval(0, 10, 0, 20, 0.05, "miettinen-nurminen")
    assert (round(lo, 2), round(hi, 2)) == (-0.17, 0.28)
    lo, hi = bk.diff_interval(10, 10, 20, 20, 0.05, "miettinen-nurminen")
    assert (round(lo, 2), round(hi, 2)) == (-0.28, 0.17)
    assert bk.diff_interval(0, 10, 0, 20, 0.05, "wald") == (
        0.0,
        0.0,
    )  # Example 3: the usual interval is 0.00 to 0.00


# =============================================== Fagerland, Lydersen & Laake (2011) Table 3: 7/34 vs 1/34
def test_fagerland_table3_wald_agresti_caffo_newcombe():
    printed = {"wald": (0.029, 0.32), "agresti-caffo": (0.012, 0.32), "newcombe": (0.019, 0.34)}
    for method, (lo, hi) in printed.items():
        got = bk.diff_interval(7, 34, 1, 34, 0.05, method)
        assert round(got[0], 3) == lo and round(got[1], 2) == hi, (method, got)


def _score_statistic_mn(x1, n1, x2, n2, delta, corrected):
    """Independent M-N score statistic: restricted MLE found by brute-force search, not by a root finder."""
    lo, hi = max(0.0, delta) + 1e-12, min(1.0, 1.0 + delta) - 1e-12
    p = np.linspace(lo, hi, 400001)
    ll = stats.binom.logpmf(x1, n1, p) + stats.binom.logpmf(x2, n2, np.clip(p - delta, 0, 1))
    i = int(np.nanargmax(ll))
    q1 = np.linspace(p[max(i - 1, 0)], p[min(i + 1, p.size - 1)], 20001)
    ll = stats.binom.logpmf(x1, n1, q1) + stats.binom.logpmf(x2, n2, np.clip(q1 - delta, 0, 1))
    q1 = q1[int(np.nanargmax(ll))]
    q2 = q1 - delta
    var = q1 * (1 - q1) / n1 + q2 * (1 - q2) / n2
    if corrected:
        var *= (n1 + n2) / (n1 + n2 - 1)
    return (x1 / n1 - x2 / n2 - delta) / math.sqrt(var)


def test_fagerland_table3_score_row_is_the_uncorrected_mee_interval():
    """The printed 'Miettinen-Nurminen' row (0.028, 0.34) is what the *Mee* interval gives, not the N/(N-1)-corrected one.

    ``miettinen-nurminen`` returns (0.0270, 0.3453) here, and an independent brute-force evaluation of the corrected
    score statistic is +-1.96 at exactly those limits, so the library follows the paper's own definition (its equation 9
    carries the correction); the printed row is a one-row inconsistency in the paper.
    """
    mee = bk.diff_interval(7, 34, 1, 34, 0.05, "mee")
    assert (round(mee[0], 3), round(mee[1], 2)) == (0.028, 0.34)
    mn = bk.diff_interval(7, 34, 1, 34, 0.05, "miettinen-nurminen")
    assert mn == pytest.approx((0.0270, 0.3453), abs=2e-4)
    z = stats.norm.ppf(0.975)
    assert _score_statistic_mn(7, 34, 1, 34, mn[0], True) == pytest.approx(z, abs=2e-3)
    assert _score_statistic_mn(7, 34, 1, 34, mn[1], True) == pytest.approx(-z, abs=2e-3)


# ================================================================= Blaker (2000) Table 1, 1 - alpha = .95
BLAKER = {  # method: (mean coverage, minimum coverage, average width) for n = 5, 10, 30, 50
    "clopper-pearson": {
        "mean": (0.990, 0.984, 0.973, 0.969),
        "min": (0.975, 0.961, 0.951, 0.953),
        "width": (0.678, 0.508, 0.299, 0.231),
    },
    "blaker": {
        "mean": (0.980, 0.973, 0.963, 0.960),
        "min": (0.950, 0.950, 0.950, 0.950),
        "width": (0.627, 0.476, 0.283, 0.221),
    },
    "add4": {
        "mean": (0.965, 0.964, 0.960, 0.958),
        "min": (0.879, 0.917, 0.934, 0.935),
        "width": (0.586, 0.457, 0.279, 0.218),
    },
    "wilson": {
        "mean": (0.955, 0.954, 0.953, 0.952),
        "min": (0.832, 0.835, 0.837, 0.838),
        "width": (0.558, 0.435, 0.271, 0.213),
    },
}
BLAKER_N = (5, 10, 30, 50)
Z95 = stats.norm.ppf(0.975)


def _table_limits(method, n):
    x = np.arange(n + 1)
    if method == "clopper-pearson":
        with np.errstate(all="ignore"):
            lo, up = stats.beta.ppf(0.025, x, n - x + 1), stats.beta.ppf(0.975, x + 1, n - x)
        lo[0], up[n] = 0.0, 1.0  # the beta quantiles are undefined at the two boundary rows
        return lo, up
    if method == "blaker":
        d = bk.ciblaker(n, 0.05)
        return d.iloc[:, 1].to_numpy(float), d.iloc[:, 2].to_numpy(float)
    if (
        method == "add4"
    ):  # 'adjusted Wald': n + 4 trials and (x + 2)/(n + 4), limits clipped to [0, 1]
        pt = (x + 2) / (n + 4)
        h = Z95 * np.sqrt(pt * (1 - pt) / (n + 4))
        return np.clip(pt - h, 0, 1), np.clip(pt + h, 0, 1)
    lims = np.array([bk.interval(int(k), n, 0.05, "wilson") for k in x])
    return lims[:, 0], lims[:, 1]


def _mean_coverage(n, lo, up):
    """Exact integral of the coverage probability over p in [0, 1] (Beta CDF identity)."""
    x = np.arange(n + 1)
    return float(
        np.sum(stats.beta.cdf(up, x + 1, n - x + 1) - stats.beta.cdf(lo, x + 1, n - x + 1))
        / (n + 1)
    )


def _min_coverage(n, lo, up):
    x = np.arange(n + 1)
    breaks = np.unique(np.concatenate([lo, up]))
    p = np.concatenate([np.linspace(0, 1, 4001), breaks, breaks + 1e-9, breaks - 1e-9])
    p = p[(p > 1e-7) & (p < 1 - 1e-7)]
    pmf = stats.binom.pmf(x[:, None], n, p[None, :])
    inside = (lo[:, None] <= p[None, :]) & (p[None, :] <= up[:, None])
    return float((pmf * inside).sum(0).min())


@pytest.mark.parametrize("method", sorted(BLAKER))
@pytest.mark.parametrize("k", range(4))
def test_blaker_table1(method, k):
    n = BLAKER_N[k]
    lo, up = _table_limits(method, n)
    want = BLAKER[method]
    assert _mean_coverage(n, lo, up) == pytest.approx(want["mean"][k], abs=6e-4)
    assert float(np.sum(up - lo) / (n + 1)) == pytest.approx(want["width"][k], abs=6e-4)
    # the paper's minimum is taken over a grid of p, so it can sit slightly above the exact infimum used here
    got_min = _min_coverage(n, lo, up)
    assert want["min"][k] - 3e-3 <= got_min <= want["min"][k] + 6e-4


# ================================================================ Sterne (1954), p. 277: n = 1..10, 50% and 90%
STERNE = {
    1: ["0.00 0.50 0.00 0.90", ".50 1.00 .10 1.00"],
    2: ["0.00 0.50 0.000 0.68", ".29 .71 .051 .949", ".50 1.00 .32 1.00"],
    3: ["0.00 0.37 0.000 0.54", ".21 .63 .035 .80", ".37 .79 .20 .965", ".63 1.00 .46 1.00"],
    4: [
        "0.00 0.29 0.000 0.50",
        ".16 .50 .026 .68",
        ".29 .71 .14 .86",
        ".50 .84 .32 .974",
        ".71 1.00 .50 1.00",
    ],
    5: [
        "0.00 0.24 0.000 0.40",
        ".13 .41 .021 .60",
        ".24 .59 .11 .75",
        ".41 .76 .25 .89",
        ".59 .87 .40 .979",
        ".76 1.00 .60 1.00",
    ],
    6: [
        "0.00 0.21 0.000 0.34",
        ".11 .35 .017 .54",
        ".21 .50 .093 .67",
        ".35 .65 .20 .80",
        ".50 .79 .33 .907",
        ".65 .89 .46 .983",
        ".79 1.00 .66 1.00",
    ],
    7: [
        "0.000 0.18 0.000 0.35",
        ".094 .31 .015 .50",
        ".18 .44 .079 .65",
        ".31 .56 .17 .72",
        ".44 .69 .28 .83",
        ".56 .82 .35 .921",
        ".69 .906 .50 .985",
        ".82 1.00 .65 1.00",
    ],
    8: [
        "0.000 0.16 0.000 0.31",
        ".083 .27 .013 .44",
        ".16 .39 .069 .56",
        ".27 .51 .15 .69",
        ".39 .61 .24 .76",
        ".49 .73 .31 .85",
        ".61 .84 .44 .931",
        ".73 .917 .56 .987",
        ".84 1.00 .69 1.00",
    ],
    9: [
        "0.000 0.14 0.000 0.28",
        ".074 .25 .012 .39",
        ".14 .37 .061 .52",
        ".25 .50 .13 .61",
        ".34 .59 .21 .72",
        ".41 .66 .28 .79",
        ".50 .75 .39 .87",
        ".63 .86 .48 .939",
        ".75 .926 .61 .988",
        ".86 1.00 .72 1.00",
    ],
    10: [
        "0.000 0.13 0.000 0.25",
        ".067 .22 .010 .40",
        ".13 .36 .055 .50",
        ".22 .45 .12 .60",
        ".30 .55 .19 .66",
        ".36 .64 .25 .75",
        ".45 .70 .34 .81",
        ".55 .78 .40 .88",
        ".64 .87 .50 .945",
        ".78 .933 .60 .990",
        ".87 1.00 .75 1.00",
    ],
}


@pytest.mark.parametrize("n", sorted(STERNE))
def test_sterne_1954_table(n):
    """All 2 x 2 x (n + 1) printed limits (the table gives 50% and 90% limits, i.e. alpha = 0.5 and 0.1)."""
    for s, row in enumerate(STERNE[n]):
        cells = row.split()
        for k, (alpha, side) in enumerate(((0.5, 0), (0.5, 1), (0.1, 0), (0.1, 1))):
            decimals = len(cells[k].split(".")[1])
            got = bk.interval(s, n, alpha, "sterne")[side]
            assert abs(got - float(cells[k])) <= 0.5 * 10**-decimals + 1e-9, (
                n,
                s,
                alpha,
                side,
                got,
                cells[k],
            )


# ================================================== Casella (1986), Table 1: lower endpoints of the class R_alpha
# "v+-r" is a range of coincidental points (Blyth-Still takes the midpoint), "1-lk" means 1 - l_k; cells "a|b" are alpha = .05 | .01.
CASELLA = {
    6: ".009|.002 .063|.027 .153|.085 .271|.173 .406±.012|.295 1-l5|.465",
    7: ".007|.001 .053|.023 .129|.071 .225|.142 .341|.237 .446|.357 .623|.517",
    8: ".006|.001 .046|.020 .111|.061 .193|.121 .289|.198 .356±.044|.293 .500|.410 1-l6|.550",
    9: ".006|.001 .041|.017 .098|.053 .169|.105 .251|.171 .314±.031|.250 .442|.343 .557|.428±.027 1-l6|1-l8",
    10: ".005|.001 .037|.016 .087|.047 .150|.093 .222|.150 .281±.022|.218 .381|.297 .444±.049|.379±.009 1-l8|.488 1-l6|1-l8",
    11: ".005|.001 .033|.014 .079|.043 .135|.084 .200|.134 .255±.016|.194 .333|.263 .400±.036|.339 .500|.408 1-l8|.500 1-l6|.641",
    12: ".004|.001 .030|.013 .072|.039 .123|.076 .181|.122 .233±.012|.174 .294|.235 .365±.026|.302 .455±.017|.348±.029 1-l9|.451±.011 1-l8|1-l10 1-l6|1-l9",
    13: ".004|.001 .028|.012 .066|.036 .113|.069 .166|.111 .224|.159 .261|.213 .336±.019|.273 .413|.319±.020 .480|.406 .566|.477 1-l8|.571 .775|1-l9",
    14: ".004|.001 .026|.011 .061|.033 .104|.064 .153|.102 .206|.146 .235±.028|.195 .311±.014|.249 .371|.294±.013 .423±.037|.363 .500|.416±.027 1-l10|.500 1-l8|1-l11 1-l7|1-l9",
    15: ".003|.001 .024|.010 .057|.031 .097|.059 .142|.094 .191|.135 .217±.025|.179 .294|.229 .333|.273±.009 .393±.029|.328 .465±.025|.385±.017 1-l11|.462±.009 1-l10|1-l12 .698|1-l11 1-l7|1-l9",
}
# One printed value is excluded: n = 7, alpha = .01, x = 7 (0.517); see test_casella_n7_alpha01_x7_printed_value_loses_coverage.
CASELLA_SKIP = {(7, 0.01, 7)}
# The printed endpoints are rounded values of a hand-run algorithm; nine cells sit 0.0007-0.0010 from ours.
CASELLA_TOL = 1.2e-3


def _casella_cells(n, which):
    cells = {x + 1: c.split("|")[which] for x, c in enumerate(CASELLA[n].split())}
    out = {}
    for x, c in cells.items():
        if not c.startswith("1-"):
            m = re.match(r"^([\d.]+)(?:±([\d.]+))?$", c)
            out[x] = (float(m.group(1)), float(m.group(2) or 0.0))
    for x, c in cells.items():
        if c.startswith("1-"):
            v, r = out[int(c[3:])]
            out[x] = (1 - v, r)
    return out


@pytest.mark.parametrize("n", sorted(CASELLA))
def test_casella_1986_table1_blyth_still_casella_lies_in_the_published_class(n):
    for which, alpha in ((0, 0.05), (1, 0.01)):
        for x, (v, r) in _casella_cells(n, which).items():
            if (n, alpha, x) in CASELLA_SKIP:
                continue
            got = bk.interval(x, n, alpha, "bsc")[0]
            assert abs(got - v) <= r + CASELLA_TOL, (n, alpha, x, got, v, r)


def test_casella_n7_alpha01_x7_printed_value_loses_coverage():
    """Printed l_7 = .517 (with u_0 = 1 - l_7 = .483) leaves theta = .5 uncovered by both x = 0 and x = 7.

    Then coverage at .5 is 1 - 2/128 = 0.984 < 0.99, contradicting the paper's own requirement, so the printed value
    looks like a misprint; the library's 0.5 gives exact coverage 0.99 there.
    """
    n, alpha = 7, 0.01
    assert 1 - 2 * 0.5**7 < 1 - alpha
    ours = bk.interval(7, n, alpha, "bsc")[0]
    assert ours == pytest.approx(0.5, abs=1e-6)
    lims = np.array([bk.interval(x, n, alpha, "bsc") for x in range(n + 1)])
    cover_half = sum(
        stats.binom.pmf(x, n, 0.5) for x in range(n + 1) if lims[x, 0] <= 0.5 <= lims[x, 1]
    )
    assert cover_half >= 1 - alpha - 1e-12


# ======================================================================= definitions (text-level checks)
def test_hauck_anderson_is_unbiased_se_plus_one_over_two_nmin():
    """Hauck & Anderson (1986): d +- {z SE_u + 1/(2 min(N1, N2))}, SE_u^2 = p1 q1/(N1-1) + p2 q2/(N2-1)."""
    x1, n1, x2, n2 = 12, 40, 5, 25
    p1, p2, z = x1 / n1, x2 / n2, stats.norm.ppf(0.975)
    half = z * math.sqrt(p1 * (1 - p1) / (n1 - 1) + p2 * (1 - p2) / (n2 - 1)) + 1 / (
        2 * min(n1, n2)
    )
    got = bk.diff_interval(x1, n1, x2, n2, 0.05, "hauck-anderson")
    assert got == pytest.approx((p1 - p2 - half, p1 - p2 + half), abs=1e-12)


def test_agresti_caffo_adds_one_success_and_one_failure_to_each_sample():
    """Agresti & Caffo (2000): sample i is treated as n_i + 2 trials with p~_i = (x_i + 1)/(n_i + 2)."""
    x1, n1, x2, n2 = 3, 11, 9, 14
    t1, t2, z = (x1 + 1) / (n1 + 2), (x2 + 1) / (n2 + 2), stats.norm.ppf(0.975)
    half = z * math.sqrt(t1 * (1 - t1) / (n1 + 2) + t2 * (1 - t2) / (n2 + 2))
    assert bk.diff_interval(x1, n1, x2, n2, 0.05, "agresti-caffo") == pytest.approx(
        (t1 - t2 - half, t1 - t2 + half), abs=1e-12
    )


def test_brown_li_jeffreys_estimate_interval_uses_shrunken_proportions_with_unshrunken_sample_sizes():
    """Brown & Li (2005) eq. (6): p~ = (x + 1/2)/(m + 1) and variance p~ q~ / m + p~ q~ / n."""
    x1, n1, x2, n2 = 4, 18, 11, 23
    t1, t2, z = (x1 + 0.5) / (n1 + 1), (x2 + 0.5) / (n2 + 1), stats.norm.ppf(0.975)
    half = z * math.sqrt(t1 * (1 - t1) / n1 + t2 * (1 - t2) / n2)
    assert bk.diff_interval(x1, n1, x2, n2, 0.05, "brown-li") == pytest.approx(
        (t1 - t2 - half, t1 - t2 + half), abs=1e-12
    )


def test_shifted_arcsine_uses_anscombes_centre_with_the_plain_arcsine_width():
    """Anscombe (1948) s3 gives the variance of arcsin sqrt((r + 3/8)/(n + 3/4)) as ~1/(4(n + 1/2)).

    ``arcsine-shifted`` deliberately keeps DescTools'/DBCI's width z/(2 sqrt(n)), so it is *not* Anscombe's own interval; this
    pins that documented behaviour.
    """
    z = stats.norm.ppf(0.975)
    for x, n in [(5, 20), (3, 50), (40, 100)]:
        c = math.asin(math.sqrt((x + 3 / 8) / (n + 3 / 4)))
        h = z / (2 * math.sqrt(n))
        want = (math.sin(max(c - h, 0)) ** 2, math.sin(min(c + h, math.pi / 2)) ** 2)
        assert bk.interval(x, n, 0.05, "arcsine-shifted") == pytest.approx(want, abs=1e-12)


# ============================================================================== Mattner (2025), Theorem 4.1
@pytest.mark.parametrize("alpha", [0.1, 0.05, 0.02, 0.01])
def test_mattner_theorem_4_1_bounds_the_clopper_pearson_upper_limit(alpha):
    """p_U(x) < p^ + z/sqrt(n) sqrt(p^q^ + (1 + z^2/9)/n) + (1 + z^2/3)/n, z the one-sided quantile."""
    z = stats.norm.isf(alpha / 2)
    for n in (1, 2, 5, 17, 50, 120, 400):
        _, hi = bk.limits(n, alpha, "exact")
        ph = np.arange(n + 1) / n
        bound = (
            ph + z / np.sqrt(n) * np.sqrt(ph * (1 - ph) + (1 + z * z / 9) / n) + (1 + z * z / 3) / n
        )
        assert (hi[:-1] < bound[:-1]).all(), (n, alpha)  # x = n has the trivial limit 1
    assert bk.interval(10, 50, 0.05, "exact")[1] == pytest.approx(0.3372, abs=5e-5)
