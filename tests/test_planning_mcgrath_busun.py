"""Planning additions: worst-case width (Bu & Sun 2024) and relative margin of error (McGrath & Burke 2024).

Golden data were read from the page images of the cited tables.

* Bu & Sun (2024), IEEE TSE 50, Table II: Okamoto and Clopper-Pearson sample sizes for five (epsilon, delta).
* McGrath & Burke (2024), Amer. Statist. 78: Table 1 (sizes for epsilon_R = 0.4, two significant digits),
  Table 7 (p = 0.1, n = 150..200), Table 9 (p = 1e-6, n = 15e6), Table 11 (p* = 0.1), Table 13 (p = 0.01).
"""

import math

import numpy as np
import pytest

import binomcikit as bk
from binomcikit import planning as P

# ---------------------------------------------------------------- Bu & Sun (2024), Table II
BU_SUN = [  # (epsilon, delta, Okamoto, Clopper-Pearson worst-case)
    (0.1, 0.1, 150, 76),
    (0.05, 0.05, 738, 402),
    (0.05, 0.01, 1060, 680),
    (0.01, 0.05, 18445, 9701),
    (0.01, 0.01, 26492, 16684),
]


@pytest.mark.parametrize("eps,delta,okamoto,cp", BU_SUN)
def test_bu_sun_table_ii(eps, delta, okamoto, cp):
    assert P.sample_size_okamoto(eps, delta) == okamoto
    assert P.sample_size_worst(2 * eps, delta) == cp
    assert bk.sample_size(2 * eps, delta, method="exact", criterion="worst") == cp
    assert bk.sample_size(2 * eps, delta, criterion="okamoto") == okamoto


@pytest.mark.parametrize("eps,delta,okamoto,cp", BU_SUN[:3])
def test_worst_case_width_stays_feasible_for_larger_n(eps, delta, okamoto, cp):
    """Bu & Sun: once the worst-case CP width is <= 2 epsilon it does not become infeasible again."""
    for n in range(cp, cp + 120):
        assert P._worst_width("exact", n, delta)[0] <= 2 * eps + 1e-12


def test_worst_case_is_one_trial_below_infeasible_and_details():
    n = P.sample_size_worst(0.2, 0.1)
    assert P._worst_width("exact", n - 1, 0.1)[0] > 0.2
    d = bk.sample_size(0.2, 0.1, method="exact", criterion="worst", details=True)
    assert d["n"] == n and d["okamoto"] == 150 and 0.19 < d["width"] <= 0.2
    assert abs(d["worst_x"] - n / 2) <= 3  # the worst outcome is near the middle


def test_worst_case_needs_more_than_the_plug_in_rule_at_the_mode():
    # the plug-in rule at p0 = 0.5 looks only at x = n/2; worst-case over x can be larger for Wilson
    assert bk.sample_size(0.2, 0.1, method="wilson", criterion="worst") >= bk.sample_size(
        0.2, 0.1, method="wilson"
    ) - 1


def test_sample_size_criterion_errors():
    with pytest.raises(ValueError):
        bk.sample_size(0.2, criterion="best")
    with pytest.raises(ValueError):
        bk.sample_size(1.5, criterion="okamoto")
    with pytest.raises(ValueError):
        P.sample_size_okamoto(0, 0.05)


# ---------------------------------------------------------------- McGrath & Burke (2024), Table 1
def _two_sig(x):
    return float(f"{x:.1e}")


# epsilon_R = 0.4; p* = 1e-1 ... 1e-6; entries are a.b * 10^k
TABLE1 = {
    "wald": [2.2e2, 2.4e3, 2.4e4, 2.4e5, 2.4e6, 2.4e7],
    "exact": [3.0e2, 3.3e3, 3.4e4, 3.4e5, 3.4e6, 3.4e7],
    "wilson": [2.2e2, 2.5e3, 2.5e4, 2.5e5, 2.5e6, 2.5e7],
    "agresti-coull": [2.3e2, 2.5e3, 2.6e4, 2.6e5, 2.6e6, 2.6e7],
}


@pytest.mark.parametrize("method", TABLE1)
def test_mcgrath_burke_table_1(method):
    got = [
        P.sample_size_relative(0.4, p, 0.05, method) for p in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6)
    ]
    assert [_two_sig(g) for g in got] == TABLE1[method]


def test_wald_relative_size_is_the_closed_form_and_exact_is_about_40_percent_larger():
    z = 1.959963984540054
    assert P.sample_size_relative(0.4, 0.05, 0.05, "wald") == math.ceil(
        z * z * 0.95 / (0.16 * 0.05)
    )
    n_w, n_cp = (P.sample_size_relative(0.4, 1e-3, 0.05, m) for m in ("wald", "exact"))
    assert 1.3 < n_cp / n_w < 1.5


def test_relative_size_is_minimal_for_wilson_and_exact():
    for m in ("wilson", "agresti-coull", "exact"):
        n = P.sample_size_relative(0.3, 0.05, 0.05, m)
        eps = 0.3 * 0.05
        z = 1.959963984540054
        if m == "wilson":
            hw = lambda k: z * math.sqrt(0.05 * 0.95 / k + z * z / (4 * k * k)) / (1 + z * z / k)  # noqa: E731
        elif m == "agresti-coull":
            def hw(k):
                nt = k + z * z
                pt = (0.05 * k + z * z / 2) / nt
                return z * math.sqrt(pt * (1 - pt) / nt)
        else:
            from binomcikit.planning import _real_interval

            def hw(k):
                lo, hi = _real_interval("exact", k, 0.05, np.array(0.05 * k))
                return max(float(hi) - 0.05, 0.05 - float(lo))
        assert hw(n) <= eps + 1e-15 and hw(n - 1) > eps, m


# ---------------------------------------------------------------- performance tables (7, 9, 13)
# n -> {method: (coverage %, expected relative margin)}
TABLE7 = {  # p = 0.1
    150: {"wald": (92.6, 0.48), "exact": (97.2, 0.51), "wilson": (96.0, 0.48), "agresti-coull": (96.0, 0.49)},
    160: {"wald": (95.5, 0.46), "exact": (96.6, 0.49), "wilson": (95.4, 0.47), "agresti-coull": (95.4, 0.47)},
    170: {"wald": (94.8, 0.45), "exact": (96.0, 0.48), "wilson": (94.6, 0.45), "agresti-coull": (94.6, 0.46)},
    180: {"wald": (94.1, 0.43), "exact": (95.4, 0.46), "wilson": (93.9, 0.44), "agresti-coull": (96.6, 0.45)},
    190: {"wald": (93.4, 0.42), "exact": (96.1, 0.45), "wilson": (96.1, 0.43), "agresti-coull": (96.1, 0.43)},
    200: {"wald": (92.7, 0.41), "exact": (96.7, 0.44), "wilson": (95.6, 0.42), "agresti-coull": (95.6, 0.42)},
}
TABLE13 = {  # p = 0.01, "small n"
    20: {"wald": (18.2, 1.80), "exact": (98.3, 9.19), "wilson": (98.3, 8.70), "agresti-coull": (98.3, 11.36)},
    40: {"wald": (33.1, 1.73), "exact": (99.3, 5.22), "wilson": (93.9, 5.08), "agresti-coull": (99.3, 6.57)},
    60: {"wald": (45.2, 1.65), "exact": (97.8, 3.80), "wilson": (97.8, 3.72), "agresti-coull": (97.8, 4.72)},
    80: {"wald": (55.2, 1.57), "exact": (99.1, 3.07), "wilson": (95.3, 3.00), "agresti-coull": (99.1, 3.74)},
    100: {"wald": (63.3, 1.50), "exact": (98.2, 2.62), "wilson": (92.1, 2.55), "agresti-coull": (98.2, 3.13)},
}


def _check(table, p):
    for n, row in table.items():
        for method, (cov, rel) in row.items():
            r = P.relative_margin_performance(n, p, 0.05, method)
            assert 100 * r["coverage"] == pytest.approx(cov, abs=0.051), (n, method)
            assert r["expected_relative_margin"] == pytest.approx(rel, abs=0.0051), (n, method)


def test_mcgrath_burke_table_7():
    _check(TABLE7, 0.1)


def test_mcgrath_burke_table_13_uses_the_unclamped_margin():
    _check(TABLE13, 0.01)


def test_mcgrath_burke_table_9_large_n():
    # p = 1e-6, n = 15.0e6 (row of Table 9)
    row = {"wald": (91.9, 0.50), "exact": (96.3, 0.54), "wilson": (94.9, 0.52), "agresti-coull": (94.9, 0.53)}
    for method, (cov, rel) in row.items():
        r = P.relative_margin_performance(15_000_000, 1e-6, 0.05, method)
        assert 100 * r["coverage"] == pytest.approx(cov, abs=0.051), method
        assert r["expected_relative_margin"] == pytest.approx(rel, abs=0.0051), method


def test_relative_margin_is_exposed_at_top_level_and_validated():
    assert bk.relative_margin_performance(150, 0.1, 0.05, "wald")["coverage"] == pytest.approx(0.926, abs=5e-4)
    with pytest.raises(ValueError):
        bk.relative_margin_performance(10, 0.0)
    with pytest.raises(ValueError):
        bk.sample_size_relative(0.4, 0.1, method="jeffreys")


# ---------------------------------------------------------------- Table 11 (p* = 0.1)
TABLE11_P01 = {  # scheme -> {method: n, 2 significant digits}
    "C": {"wald": 1.5e2, "exact": 5.4e1, "wilson": 3.6e1, "agresti-coull": 4.2e1},
    "D": {"wald": 2.9e2, "exact": 1.9e2, "wilson": 6.2e1, "agresti-coull": 1.0e2},
    "E": {"wald": 6.5e2, "exact": 1.2e3, "wilson": 3.5e2, "agresti-coull": 3.5e2},
}


@pytest.mark.parametrize("scheme", TABLE11_P01)
def test_mcgrath_burke_table_11_at_p_01(scheme):
    for method, want in TABLE11_P01[scheme].items():
        got = bk.sample_size_stable(0.1, 0.05, method, scheme)
        assert _two_sig(got) == want, (scheme, method, got)


def test_stable_size_really_is_the_last_failure_plus_one():
    n1 = bk.sample_size_stable(0.1, 0.05, "wilson", "D")
    ok = lambda n: (  # noqa: E731
        abs(P.relative_margin_performance(n, 0.1, 0.05, "wilson")["coverage"] - 0.95) <= 0.02 + 1e-12
        and P.relative_margin_performance(n, 0.1, 0.05, "wilson")["expected_relative_margin"] <= 0.75 + 1e-12
    )
    assert all(ok(n) for n in range(n1, n1 + 400)) and not ok(n1 - 1)


def test_stable_size_options_and_errors():
    assert bk.sample_size_stable(0.1, 0.05, "wilson", coverage_tol=0.03, max_rel_margin=1.0) == bk.sample_size_stable(
        0.1, 0.05, "wilson", "C"
    )
    with pytest.raises(ValueError):
        bk.sample_size_stable(0.1, 0.05, "wilson", "E", n_max=50)
    with pytest.raises(KeyError):
        bk.sample_size_stable(0.1, 0.05, "wilson", "Z")
