"""Paired proportions: McNemar family, exact and unconditional tests, paired-difference and odds intervals.

Golden data: Roldan-Nofuentes, Sheth & Vera-Vera (2024, Mathematics 12, 190), section 6 -- dobutamine echocardiography
(test 1) against myocardial perfusion scintigraphy (test 2) as diagnostic tests for coronary artery disease. Sensitivities
(diseased patients): table (152, 17, 7, 36); specificities (non-diseased): (25, 10, 11, 290). Printed statistics and p-values
are for the McNemar (MT), Wald (WT), modified Wald (MWT), likelihood-ratio (LRT) and relative-risk (RRT) tests.
"""

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk
from binomcikit import paired as PD

SENS = (152, 17, 7, 36)
SPEC = (25, 10, 11, 290)
# method: (chi-square, p-value) as printed
PRINTED_SENS = {
    "mcnemar": (4.167, 0.041),
    "wald": (4.250, 0.039),
    "wald-modified": (4.077, 0.0403),
    "lr": (4.296, 0.038),
    "rr": (4.169, 0.041),
}
PRINTED_SPEC = {"mcnemar": (0.048, 0.827), "wald": (0.048, 0.827), "wald-modified": (0.045, 0.831), "lr": (0.048, 0.827), "rr": (0.048, 0.827)}  # fmt: skip


@pytest.mark.parametrize("method", sorted(PRINTED_SENS))
def test_paper_example_sensitivities(method):
    r = bk.paired_test(*SENS, method)
    chi, p = PRINTED_SENS[method]
    assert r.statistic == pytest.approx(chi, abs=6e-4)
    if method != "wald-modified":
        assert r.p_value == pytest.approx(p, abs=6e-4)
    else:
        # the paper prints p = 0.0403 next to chi-square 4.077, but chi-square(1) gives 0.0435 for 4.077
        assert (
            r.p_value == pytest.approx(stats.chi2.sf(4.077, 1), abs=2e-4)
            and abs(r.p_value - p) > 3e-3
        )


@pytest.mark.parametrize("method", sorted(PRINTED_SPEC))
def test_paper_example_specificities(method):
    r = bk.paired_test(*SPEC, method)
    chi, p = PRINTED_SPEC[method]
    assert r.statistic == pytest.approx(chi, abs=6e-4)
    assert r.p_value == pytest.approx(p, abs=6e-4)


def test_paper_conclusions_sensitivities_differ_specificities_do_not():
    for m in PRINTED_SENS:
        assert bk.paired_test(*SENS, m).p_value < 0.05
        assert bk.paired_test(*SPEC, m).p_value > 0.05


def test_the_o_family_is_not_implemented_with_the_reason_documented():
    for name in ("odt", "odmt", "odtcc", "rrtcc"):
        with pytest.raises(ValueError):
            bk.paired_test(*SENS, name)
    assert "ODMT" in PD.__doc__ and "4.191" in PD.__doc__


# ----------------------------------------------------------------------------- closed forms and relations
def test_mcnemar_family_formulas():
    n11, n12, n21, n22 = 20, 12, 5, 30
    d, m, n = 7, 17, 67
    chi = lambda k: bk.paired_test(n11, n12, n21, n22, k).statistic  # noqa: E731
    assert chi("mcnemar") == pytest.approx(d**2 / m)
    assert chi("mcnemar-edwards") == pytest.approx((d - 1) ** 2 / m)
    assert chi("mcnemar-cc") == pytest.approx((d - 0.5) ** 2 / m)
    assert chi("mcnemar-cc-0.25") == pytest.approx((d - 0.25) ** 2 / m)
    assert chi("mcnemar-cc-0.125") == pytest.approx((d - 0.125) ** 2 / m)
    assert chi("mcnemar-modified") == pytest.approx(d**2 / (m + 1))
    assert chi("wald-modified") == pytest.approx(d**2 / (m + 1 - d**2 / n))
    assert chi("wald") == pytest.approx(n * d**2 / (4 * 12 * 5 + 50 * 17))
    assert chi("lr") == pytest.approx(2 * 12 * np.log(24 / 17) + 2 * 5 * np.log(10 / 17))
    assert chi("unconditional-mcnemar") == pytest.approx(n * d**2 / (m * (n + 50)))
    assert chi("revised-mcnemar") == pytest.approx(n * d**2 / ((m + 40) * (m + 60)))
    assert chi("haber") == pytest.approx(
        (d / np.sqrt(m) - 2 * np.sqrt(n) / (0.9 * (n + 1) ** 2)) ** 2
    )


def test_wald_statistic_equals_the_difference_over_its_multinomial_variance():
    n11, n12, n21, n22 = 18, 9, 4, 25
    n = n11 + n12 + n21 + n22
    var = (n12 * (n - n12) + n21 * (n - n21) + 2 * n12 * n21) / n**3
    assert bk.paired_test(n11, n12, n21, n22, "wald").statistic == pytest.approx(
        ((n12 - n21) / n) ** 2 / var
    )


def test_aliases_and_validation():
    t = (30, 11, 4, 20)
    assert bk.paired_test(*t, "MT") == bk.paired_test(*t, "mcnemar")._replace()
    assert (
        bk.paired_test(*t, "IT").p_value == bk.paired_test(*t, "yates").p_value
    )  # Irony et al. = Edwards' correction
    assert bk.paired_test(*t, "CET").p_value == bk.paired_test(*t, "exact").p_value
    assert bk.paired_test(*t, "WT").statistic == bk.paired_test(*t, "wald").statistic
    with pytest.raises(ValueError):
        bk.paired_test(*t, "sign-test")
    with pytest.raises(ValueError):
        bk.paired_test(1, -2, 3, 4)
    with pytest.raises(ValueError):
        bk.paired_test(0, 0, 0, 0)


def test_no_discordant_pairs_gives_p_value_one_for_every_method():
    df = bk.paired_tests(0, 0, 0, 12)
    assert (df.p_value == 1.0).all() and (df.statistic.isin([0.0])).sum() >= 14


# --------------------------------------------------------------------------------------------- exact tests
@pytest.mark.parametrize("n12,n21", [(0, 5), (3, 9), (7, 7), (12, 2), (1, 1)])
def test_conditional_exact_and_mid_p_against_the_binomial(n12, n21):
    m = n12 + n21
    exact = bk.paired_test(3, n12, n21, 3, "exact").p_value
    assert exact == pytest.approx(
        stats.binomtest(n12, m, 0.5).pvalue
    )  # symmetric null: minlike = 2 x tail
    mid = bk.paired_test(3, n12, n21, 3, "mid-p").p_value
    if (
        n12 != n21
    ):  # the paper's definition: the two-sided exact p-value minus the probability of the observed count
        assert mid == pytest.approx(exact - stats.binom.pmf(min(n12, n21), m, 0.5))
    else:  # an observation at the centre: 2 (P(X < c) + P(X = c) / 2) = 1
        assert mid == pytest.approx(1.0)
    assert mid <= exact + 1e-12


def _uet_brute(n11, n12, n21, n22, grid=2001):
    n = n11 + n12 + n21 + n22
    m0 = n12 + n21
    z0 = abs(n12 - n21) / np.sqrt(m0)
    cells = [
        (a, b)
        for a in range(n + 1)
        for b in range(n + 1 - a)
        if (a - b) / np.sqrt(a + b or 1) >= z0 - 1e-12 and (a + b > 0)
    ]
    best = 0.0
    for delta in np.linspace(1e-4, 1 - 1e-4, grid):
        s = sum(
            stats.multinomial.pmf((a, b, n - a - b), n, [delta / 2, delta / 2, 1 - delta])
            for a, b in cells
        )
        best = max(best, s)
    return min(1.0, 2 * best)


@pytest.mark.parametrize("tab", [(2, 6, 1, 3), (3, 3, 0, 4), (1, 4, 4, 1), (4, 7, 2, 1)])
def test_unconditional_exact_against_brute_force_enumeration(tab):
    if tab[1] == tab[2]:
        assert bk.paired_test(*tab, "uet").p_value == 1.0
        return
    assert bk.paired_test(*tab, "uet").p_value == pytest.approx(_uet_brute(*tab), abs=2e-4)


def test_unconditional_exact_is_no_more_conservative_than_the_conditional_exact_test():
    for tab in [(4, 8, 1, 3), (10, 6, 1, 9), (2, 5, 0, 6)]:
        assert bk.paired_test(*tab, "uet").p_value <= bk.paired_test(*tab, "exact").p_value + 1e-9


def _size(method, n, delta, alpha=0.05):
    """Exact type I error: P(reject H0) when p12 = p21 = delta / 2."""
    tot = 0.0
    for a in range(n + 1):
        for b in range(n + 1 - a):
            if bk.paired_test(0, a, b, n - a - b, method).p_value <= alpha:
                tot += stats.multinomial.pmf(
                    (a, b, n - a - b), n, [delta / 2, delta / 2, 1 - delta]
                )
    return tot


@pytest.mark.parametrize("method", ["exact", "unconditional-exact"])
def test_exact_tests_never_exceed_the_nominal_size(method):
    for delta in (0.2, 0.5, 0.8):
        assert _size(method, 10, delta) <= 0.05 + 1e-9


def test_mcnemar_size_is_close_to_nominal_for_a_large_sample():
    sizes = [_size("mcnemar", 60, d) for d in (0.3, 0.6)]
    assert all(0.03 < s < 0.065 for s in sizes), sizes


# ---------------------------------------------------------------------------------------------- intervals
def test_wald_interval_is_the_difference_plus_minus_z_standard_errors():
    n11, n12, n21, n22 = 40, 14, 6, 40
    n = 100
    var = (n12 * (n - n12) + n21 * (n - n21) + 2 * n12 * n21) / n**3
    h = stats.norm.isf(0.025) * np.sqrt(var)
    assert bk.paired_diff_interval(n11, n12, n21, n22, 0.05, "wald") == pytest.approx(
        (0.08 - h, 0.08 + h)
    )


@pytest.mark.parametrize(
    "tab",
    [
        (10, 5, 2, 3),
        (152, 17, 7, 36),
        (0, 6, 1, 3),
        (7, 0, 4, 9),
        (30, 8, 8, 30),
        (0, 0, 0, 10),
        (3, 0, 0, 3),
    ],
)
def test_score_interval_excludes_zero_exactly_when_mcnemar_rejects(tab):
    lo, hi = bk.paired_diff_interval(*tab, 0.05, "score")
    rejects = bk.paired_test(*tab, "mcnemar").p_value < 0.05
    assert (lo > 1e-9 or hi < -1e-9) == rejects, (tab, lo, hi)
    d = (tab[1] - tab[2]) / sum(tab)
    assert lo - 1e-12 <= d <= hi + 1e-12 and -1 <= lo and hi <= 1


def test_score_interval_is_the_score_test_inverted():
    tab = (12, 9, 3, 16)
    lo, hi = bk.paired_diff_interval(*tab, 0.05, "score")
    z = stats.norm.isf(0.025)
    assert PD._score_z(*tab, lo) == pytest.approx(z, abs=1e-8)
    assert PD._score_z(*tab, hi) == pytest.approx(-z, abs=1e-8)
    # no discordant pairs: the limits are +/- z^2 / (n + z^2)
    n = 10
    assert bk.paired_diff_interval(0, 0, 0, n, 0.05, "score")[1] == pytest.approx(
        z**2 / (n + z**2), abs=1e-9
    )


def test_score_interval_has_better_exact_coverage_than_wald():
    n = 24
    tables = [
        (a, b, c, n - a - b - c)
        for a in range(n + 1)
        for b in range(n + 1 - a)
        for c in range(n + 1 - a - b)
    ]
    iv = {
        t: (bk.paired_diff_interval(*t, 0.05, "score"), bk.paired_diff_interval(*t, 0.05, "wald"))
        for t in tables
    }

    def cover(p, which):
        d = p[1] - p[2]
        return sum(
            stats.multinomial.pmf(t, n, p)
            for t in tables
            if iv[t][which][0] - 1e-9 <= d <= iv[t][which][1] + 1e-9
        )

    rng = np.random.default_rng(7)
    ps = [rng.dirichlet([1, 1, 1, 1]) for _ in range(40)]
    sc = np.array([cover(p, 0) for p in ps])
    wd = np.array([cover(p, 1) for p in ps])
    assert sc.mean() > wd.mean() and sc.min() > wd.min()
    assert abs(sc.mean() - 0.95) < 0.015 and sc.min() > 0.92


def test_odds_interval_is_the_clopper_pearson_transform_and_matches_the_exact_test():
    lo, hi = bk.paired_odds_interval(17, 7, 0.05)
    theta = stats.beta.ppf([0.025, 0.975], [17, 18], [8, 7])
    assert (lo, hi) == pytest.approx(tuple(theta / (1 - theta)))
    for n12, n21 in [(17, 7), (9, 9), (3, 11), (5, 0), (0, 4)]:
        l, h = bk.paired_odds_interval(n12, n21, 0.05)
        assert (l <= 1 <= h) == (bk.paired_test(0, n12, n21, 0, "exact").p_value > 0.05), (n12, n21)
    assert bk.paired_odds_interval(5, 0)[1] == np.inf and bk.paired_odds_interval(0, 4)[0] == 0
    with pytest.raises(ValueError):
        bk.paired_odds_interval(0, 0)


def test_paired_table_from_two_outcome_vectors():
    a = [1, 1, 0, 1, 0, 1, 1, 0]
    b = [1, 0, 0, 1, 1, 1, 0, 0]
    assert bk.paired_table(a, b) == (3, 2, 1, 2)
    assert sum(bk.paired_table(a, b)) == len(a)
    n11, n12, n21, n22 = bk.paired_table(a, b)
    assert (n11 + n12, n11 + n21) == (sum(a), sum(b))
    with pytest.raises(ValueError):
        bk.paired_table([1, 0], [1, 0, 1])


def test_paired_tests_table_lists_every_method():
    df = bk.paired_tests(*SENS)
    assert set(df.method) == set(PD.PAIRED_METHODS) - {
        "unconditional-exact"
    } or "unconditional-exact" in set(df.method)
    assert set(df.method) <= set(PD.PAIRED_METHODS) and len(df) >= 16
    assert "unconditional-exact" not in set(
        bk.paired_tests(500, 40, 20, 440).method
    )  # n > 150: skipped by default
