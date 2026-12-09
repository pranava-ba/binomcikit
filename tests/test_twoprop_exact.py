"""Exact unconditional intervals for ``p1 - p2``: Chan-Zhang, Agresti-Min and Santner-Snell.

Every golden number below was read from a primary source in ``research/`` (page images, not OCR):

* Santner & Snell (1980), JASA 75, Table 3 (tail method, ``n1 = n2 = 2``)
* Chan & Zhang (1999), Biometrics 55, Table 1 (95%, search over the entire nuisance domain)
* Agresti & Min (2001), Biometrics 57, Table 3 (95%, ``n1 = n2 = 10``)
* Fagerland, Lydersen & Laake (2011), SMMR 24, Table 3 (7/34 vs 1/34)
"""

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk

EXACT = ("chan-zhang", "agresti-min", "santner-snell")


def _close(got, want, tol):
    return abs(got[0] - want[0]) <= tol and abs(got[1] - want[1]) <= tol


# ---- Santner & Snell (1980), Table 3: tail method, n1 = n2 = 2 -------------------------------------
SS1980 = {
    (0, 2): {0.10: (-1.0, 0.0543), 0.05: (-1.0, 0.2047), 0.01: (-1.0, 0.4687)},
    (0, 1): {0.10: (-0.9747, 0.5028), 0.05: (-0.9874, 0.6117), 0.01: (-0.9975, 0.7782)},
    (2, 2): {0.10: (-0.8048, 0.8048), 0.05: (-0.8648, 0.8648), 0.01: (-0.9411, 0.9411)},
}


@pytest.mark.parametrize("cell", sorted(SS1980))
def test_santner_snell_matches_the_1980_tail_method_table(cell):
    for alpha, want in SS1980[cell].items():
        got = bk.diff_interval(cell[0], 2, cell[1], 2, alpha, "santner-snell")
        assert _close(got, want, 1e-3), (cell, alpha, got, want)


# ---- Chan & Zhang (1999), Table 1: 95% intervals, entire nuisance domain ---------------------------
# (x1, n1, x2, n2): (S column = Santner-Snell statistic, Z2-projected column = Chan-Zhang score statistic)
CZ1999 = {
    (17, 18, 11, 18): ((-0.019, 0.629), (0.049, 0.593)),
    (12, 15, 7, 15): ((-0.056, 0.654), (-0.024, 0.637)),
    (9, 10, 5, 10): ((-0.086, 0.762), (-0.020, 0.741)),
    (0, 10, 0, 10): ((-0.456, 0.456), (-0.309, 0.309)),
    (0, 10, 0, 20): ((-0.389, 0.389), (-0.188, 0.309)),
    (1, 4, 0, 4): ((-0.510, 0.830), (-0.389, 0.806)),
    (2, 4, 1, 4): ((-0.510, 0.830), (-0.510, 0.830)),
}


@pytest.mark.parametrize("table", sorted(CZ1999))
def test_chan_zhang_1999_table1(table):
    s_col, z_col = CZ1999[table]
    assert _close(bk.diff_interval(*table, 0.05, "santner-snell"), s_col, 1.1e-3)
    assert _close(bk.diff_interval(*table, 0.05, "chan-zhang"), z_col, 1.1e-3)


# ---- Agresti & Min (2001), Table 3: n1 = n2 = 10 ---------------------------------------------------
# (x1, x2): (Chan-Zhang interval, Agresti-Min two-sided score inversion)
AM2001 = {
    (5, 0): ((0.118, 0.813), (0.132, 0.778)),
    (5, 1): ((-0.020, 0.741), (-0.001, 0.700)),
    (5, 2): ((-0.146, 0.671), (-0.142, 0.646)),
    (5, 3): ((-0.256, 0.601), (-0.249, 0.560)),
    (5, 4): ((-0.369, 0.539), (-0.349, 0.507)),
    (5, 5): ((-0.456, 0.456), (-0.419, 0.419)),
    (2, 0): ((-0.129, 0.556), (-0.132, 0.525)),
    (2, 1): ((-0.280, 0.464), (-0.265, 0.441)),
    (2, 2): ((-0.386, 0.386), (-0.377, 0.377)),
    (2, 3): ((-0.490, 0.309), (-0.455, 0.296)),
    (2, 4): ((-0.585, 0.229), (-0.551, 0.224)),
}


@pytest.mark.parametrize("cell", sorted(AM2001))
def test_agresti_min_2001_table3(cell):
    cz, am = AM2001[cell]
    assert _close(bk.diff_interval(cell[0], 10, cell[1], 10, 0.05, "chan-zhang"), cz, 1.1e-3)
    assert _close(bk.diff_interval(cell[0], 10, cell[1], 10, 0.05, "agresti-min"), am, 1.1e-3)


def test_fagerland_2011_table3_example():
    """7/34 vs 1/34: Chan-Zhang (0.019, 0.36) and Agresti-Min (0.024, 0.35), printed to 2 significant digits."""
    cz = bk.diff_interval(7, 34, 1, 34, 0.05, "chan-zhang")
    am = bk.diff_interval(7, 34, 1, 34, 0.05, "agresti-min")
    assert round(cz[0], 3) == 0.019 and round(cz[1], 2) == 0.36
    assert round(am[0], 3) == 0.024 and round(am[1], 2) == 0.35


# ---- structural properties --------------------------------------------------------------------------
@pytest.mark.parametrize("method", EXACT)
def test_swapping_the_samples_negates_the_interval(method):
    a = bk.diff_interval(3, 7, 1, 5, 0.05, method)
    b = bk.diff_interval(1, 5, 3, 7, 0.05, method)
    assert a[0] == pytest.approx(-b[1], abs=2e-6) and a[1] == pytest.approx(-b[0], abs=2e-6)


@pytest.mark.parametrize("method", EXACT)
def test_limits_stay_in_the_parameter_space_and_contain_the_estimate(method):
    for x1, n1, x2, n2 in [(0, 6, 0, 8), (6, 6, 8, 8), (0, 5, 5, 5), (2, 6, 7, 9)]:
        lo, hi = bk.diff_interval(x1, n1, x2, n2, 0.05, method)
        assert -1.0 <= lo <= x1 / n1 - x2 / n2 <= hi <= 1.0


@pytest.mark.parametrize("method", EXACT)
def test_coverage_never_falls_below_nominal(method):
    """The defining 'exact' property, checked directly: P(interval contains p1 - p2) >= 1 - alpha."""
    n1, n2, alpha = 4, 5, 0.05
    table = {
        (a, b): bk.diff_interval(a, n1, b, n2, alpha, method)
        for a in range(n1 + 1)
        for b in range(n2 + 1)
    }
    for p1, p2 in [
        (0.1, 0.1),
        (0.5, 0.5),
        (0.9, 0.2),
        (0.3, 0.7),
        (0.05, 0.6),
        (0.99, 0.01),
        (0.5, 0.05),
    ]:
        delta = p1 - p2
        cover = sum(
            stats.binom.pmf(a, n1, p1) * stats.binom.pmf(b, n2, p2)
            for (a, b), (lo, hi) in table.items()
            if lo - 1e-9 <= delta <= hi + 1e-9
        )
        assert cover >= 1 - alpha - 1e-6, (method, p1, p2, cover)


def test_agresti_min_is_never_wider_than_chan_zhang_here():
    """Agresti & Min report their two-sided inversion is shorter; every row of their Table 3 agrees."""
    for (x1, x2), (cz, am) in AM2001.items():
        got_cz = bk.diff_interval(x1, 10, x2, 10, 0.05, "chan-zhang")
        got_am = bk.diff_interval(x1, 10, x2, 10, 0.05, "agresti-min")
        assert got_am[1] - got_am[0] <= got_cz[1] - got_cz[0] + 1e-6


# ---- API ---------------------------------------------------------------------------------------------
def test_exact_methods_are_listed_as_exact_unconditional():
    cat = bk.list_diff_methods().set_index("method")
    for m in EXACT:
        assert m in cat.index
        assert cat.loc[m, "cost"] == "exact-unconditional"


def test_diff_ci_row_for_an_exact_method():
    row = bk.diff_ci(7, 34, 1, 34, 0.05, "chan-zhang").iloc[0]
    assert row["method"] == "chan-zhang" and row["lower"] == pytest.approx(0.0194, abs=2e-3)


def test_oversized_tables_are_refused_with_a_pointer_to_the_asymptotic_methods():
    with pytest.raises(ValueError, match="asymptotic|max_cells"):
        bk.diff_interval(200, 400, 150, 400, 0.05, "chan-zhang")


def test_array_inputs_are_supported_like_the_other_methods():
    lo, hi = bk.diff_interval(np.array([2, 3]), 6, np.array([1, 1]), 6, 0.05, "agresti-min")
    assert lo.shape == hi.shape == (2,)
    assert np.all(lo < hi)


# ---- Zielinski (2022), REVSTAT 18: 'A new exact confidence interval...' is exact only on average over theta1 ----
# Table 1 (n1 = n2 = 10, gamma = 0.95): interval for each observed difference u = k1/10 - k2/10 (u < 0 by symmetry)
ZIELINSKI_TABLE1 = {
    0.0: (-0.4270, 0.4270), 0.1: (-0.3319, 0.5171), 0.2: (-0.2326, 0.6019), 0.3: (-0.1291, 0.6813),
    0.4: (-0.0212, 0.7551), 0.5: (0.0760, 0.8227), 0.6: (0.1745, 0.8832), 0.7: (0.2798, 0.9350),
    0.8: (0.3940, 0.9751), 0.9: (0.5214, 0.9975), 1.0: (0.6733, 1.0000),
}  # fmt: skip


def test_zielinski_2022_intervals_do_not_cover_every_theta_pair():
    """His coverage statement is for the mixture over theta1 (uniform on its range), not for fixed (theta1, theta2).

    Computed directly from his printed Table 1, the true coverage of the nominal 95% interval falls to about 0.93 near
    theta1 = theta2 = 0.5, so it is not an exact *unconditional* interval and is not implemented as one.
    """
    n = 10
    table = dict(ZIELINSKI_TABLE1)
    table.update({-u: (-hi, -lo) for u, (lo, hi) in ZIELINSKI_TABLE1.items() if u > 0})
    table[0.0] = ZIELINSKI_TABLE1[0.0]

    def coverage(t1, t2):
        total = 0.0
        for k1 in range(n + 1):
            for k2 in range(n + 1):
                lo, hi = table[round((k1 - k2) / n, 1)]
                if lo - 1e-12 <= t1 - t2 <= hi + 1e-12:
                    total += stats.binom.pmf(k1, n, t1) * stats.binom.pmf(k2, n, t2)
        return total

    worst = min(
        coverage(a, b) for a in np.linspace(0.4, 0.6, 21) for b in np.linspace(0.4, 0.6, 21)
    )
    assert worst < 0.94
    # the Santner-Snell tail method is wider here and does hold the level at the same point
    lo, hi = bk.diff_interval(5, 10, 5, 10, 0.05, "santner-snell")
    assert hi > 0.4270 and lo < -0.4270


# ---------------------------------------------------------------- Berger-Boos restriction (Chan & Zhang 1999)
# Chan & Zhang (1999), Biometrics 55, Table 1, 95 %: Santner-Snell ("simple statistic S") and Chan-Zhang (delta-projected
# Z2) intervals, searching the whole nuisance range (gamma = 0) and a restricted range (gamma = 0.001).
BB_TABLE_1 = [  # ((x1, n1, x2, n2), S g=0, Z2 g=0, S g=.001, Z2 g=.001)
    ((17, 18, 11, 18), (-0.019, 0.629), (0.049, 0.593), (-0.019, 0.630), (0.047, 0.595)),
    ((9, 10, 5, 10), (-0.086, 0.762), (-0.020, 0.741), (-0.089, 0.764), (-0.024, 0.743)),
    ((12, 15, 7, 15), (-0.056, 0.654), (-0.024, 0.637), (-0.059, 0.656), (-0.027, 0.639)),
    ((0, 10, 0, 10), (-0.456, 0.456), (-0.309, 0.309), (-0.424, 0.424), (-0.311, 0.311)),
    ((0, 10, 0, 20), (-0.389, 0.389), (-0.188, 0.309), (-0.272, 0.378), (-0.190, 0.311)),
    ((1, 4, 0, 4), (-0.510, 0.830), (-0.389, 0.806), (-0.515, 0.832), (-0.394, 0.809)),
    ((2, 4, 1, 4), (-0.510, 0.830), (-0.510, 0.830), (-0.515, 0.832), (-0.515, 0.832)),
]  # fmt: skip


@pytest.mark.parametrize(
    "row", BB_TABLE_1, ids=lambda r: "{}/{} vs {}/{}".format(r[0][0], r[0][1], r[0][2], r[0][3])
)
def test_chan_zhang_1999_table_1_with_and_without_the_restricted_search(row):
    tab, s0, z0, s1, z1 = row
    for method, gamma, want in (
        ("santner-snell", 0.0, s0),
        ("chan-zhang", 0.0, z0),
        ("santner-snell", 0.001, s1),
        ("chan-zhang", 0.001, z1),
    ):
        got = bk.diff_interval(*tab, 0.05, method, berger_boos=gamma)
        assert got == pytest.approx(want, abs=1.1e-3), (tab, method, gamma)


def _coverage_grid(n1, n2, method, gamma, alpha=0.05, k=11):
    ivs = {
        (a, b): bk.diff_interval(a, n1, b, n2, alpha, method, berger_boos=gamma)
        for a in range(n1 + 1)
        for b in range(n2 + 1)
    }
    worst = 1.0
    for p1 in np.linspace(0.02, 0.98, k):
        for p2 in np.linspace(0.02, 0.98, k):
            d = p1 - p2
            cov = sum(
                stats.binom.pmf(a, n1, p1) * stats.binom.pmf(b, n2, p2)
                for (a, b), (lo, hi) in ivs.items()
                if lo - 1e-9 <= d <= hi + 1e-9
            )
            worst = min(worst, cov)
    return worst


@pytest.mark.parametrize("method", ["chan-zhang", "agresti-min"])
def test_berger_boos_intervals_keep_the_exact_guarantee(method):
    # The restriction shrinks the nuisance range but the penalty (alpha/2 - gamma per tail) keeps coverage >= 1 - alpha.
    assert _coverage_grid(4, 3, method, 0.001) >= 0.95 - 2e-3


def test_berger_boos_changes_the_interval_only_slightly_for_tiny_gamma_and_validates():
    plain = bk.diff_interval(9, 10, 5, 10, 0.05, "chan-zhang")
    tiny = bk.diff_interval(9, 10, 5, 10, 0.05, "chan-zhang", berger_boos=1e-7)
    assert tiny == pytest.approx(plain, abs=2e-3)
    wider_or_equal = bk.diff_interval(9, 10, 5, 10, 0.05, "chan-zhang", berger_boos=0.01)
    assert (
        wider_or_equal[1] - wider_or_equal[0] >= plain[1] - plain[0] - 1e-3
    )  # the tail penalty costs width here
    with pytest.raises(ValueError):
        bk.diff_interval(
            9, 10, 5, 10, 0.05, "chan-zhang", berger_boos=0.03
        )  # needs gamma < alpha / 2
    with pytest.raises(ValueError):
        bk.diff_interval(
            9, 10, 5, 10, 0.05, "agresti-min", berger_boos=0.02
        )  # needs gamma < alpha / 4
    with pytest.raises(ValueError):
        bk.diff_interval(9, 10, 5, 10, 0.05, "newcombe", berger_boos=0.001)  # exact methods only
