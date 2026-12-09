"""Two-proportion intervals from Cao, Wang & Xie (2025) and Mohammed (2026).

* Cao, Wang & Xie (2025), Stat. Methods Med. Res. 34, 98-110: Table 4 (total interval length TIL and infimum coverage ICP
  of five 95 % intervals at balanced sample sizes), Table 5 ((7, 18, 1, 18)) and Table 6 ((21, 23, 15, 18)) limits.
  Implemented here: the fiducial and hybrid-score intervals (closed form), Agresti-Min (existing) and the "most probable" (MP)
  interval with the h-function improvement.
* Mohammed (2026), arXiv:2609.10865: the elliptically optimal (EO) interval -- Fig. 9 intervals, the d = 1 limit, Tables 2 and 3
  (exact coverage of EO, Wald and Newcombe).
"""

import os

import numpy as np
import pytest
from scipy import stats

import binomcikit as bk
from binomcikit import twoprop_optimal as O


# ------------------------------------------------------------------------------------ helpers
def _til(n1, n2, kernel):
    return sum(
        min(kernel(a, n1, b, n2)[1], 1) - max(kernel(a, n1, b, n2)[0], -1)
        for a in range(n1 + 1)
        for b in range(n2 + 1)
    )


def _icp(n1, n2, kernel, grid=200):
    ps = np.unique(
        np.concatenate(
            [
                np.linspace(0, 1, grid + 1),
                np.geomspace(1e-6, 0.02, 60),
                1 - np.geomspace(1e-6, 0.02, 60),
            ]
        )
    )
    pm1 = stats.binom.pmf(np.arange(n1 + 1)[:, None], n1, ps[None, :])
    pm2 = stats.binom.pmf(np.arange(n2 + 1)[:, None], n2, ps[None, :])
    D = ps[:, None] - ps[None, :]
    cov = np.zeros_like(D)
    for a in range(n1 + 1):
        for b in range(n2 + 1):
            lo, hi = kernel(a, n1, b, n2)
            cov += (pm1[a][:, None] * pm2[b][None, :]) * ((D >= lo - 1e-12) & (D <= hi + 1e-12))
    return float(cov.min())


def _diff(method):
    return lambda a, b, c, d: bk.diff_interval(a, b, c, d, 0.05, method)


# ----------------------------------------------------------------- Cao et al. Table 4 (closed forms)
def test_table_4_fiducial_has_til_29_6311_and_zero_infimum_coverage():
    k = _diff("fiducial")
    assert _til(5, 5, k) == pytest.approx(29.6311, abs=5e-4)
    assert (
        _icp(5, 5, k) == 0.0
    )  # the interval for (n, 0) never reaches p1 - p2 = 1: coverage is 0 at (p1, p2) = (1, 0)
    assert bk.diff_interval(5, 5, 0, 5, 0.05, "fiducial")[1] < 1.0


def test_table_4_hybrid_score_til_and_icp():
    k = _diff("newcombe")
    assert _til(5, 5, k) == pytest.approx(30.9645, abs=5e-4)
    assert _icp(5, 5, k) == pytest.approx(0.8315, abs=2e-3)


def test_table_4_agresti_min_til_at_balanced_5_5():
    # the paper searches a 1e-4 grid for the limits (slightly wider); ours are bisected
    assert _til(5, 5, _diff("agresti-min")) == pytest.approx(34.8143, abs=1e-2)


# Tables 5 and 6, the initial intervals C_i of three methods
TABLE5 = {
    "newcombe": (0.0588, 0.5628),
    "agresti-min": (0.0619, 0.5882),
    "fiducial": (0.0634, 0.5494),
}  # (7, 18, 1, 18)
TABLE6 = {
    "newcombe": (-0.1312, 0.3138),
    "agresti-min": (-0.1462, 0.3305),
    "fiducial": (-0.1192, 0.2950),
}  # (21, 23, 15, 18)


@pytest.mark.parametrize("method", sorted(TABLE5))
def test_tables_5_and_6_initial_intervals(method):
    assert bk.diff_interval(7, 18, 1, 18, 0.05, method) == pytest.approx(TABLE5[method], abs=6e-4)
    assert bk.diff_interval(21, 23, 15, 18, 0.05, method) == pytest.approx(TABLE6[method], abs=6e-4)


# -------------------------------------------------------------------- MP interval and h-function
@pytest.fixture(scope="module")
def mp55():
    lo, hi = O.optimal_table(5, 5, 0.05, "mp", 0.004, 300)
    return lo, hi


def test_mp_interval_at_5_5_is_exact_symmetric_and_has_the_papers_total_length(mp55):
    lo, hi = mp55
    n = 5
    # Table 4: TIL of C0 is 34.9502 (the paper's 1e-4 grid makes its limits marginally wider)
    assert float((hi - lo).sum()) == pytest.approx(34.9502, abs=3e-2)
    kernel = lambda a, b, c, d: (lo[a * (d + 1) + c], hi[a * (d + 1) + c])  # noqa: E731
    assert _icp(n, n, kernel, grid=120) >= 0.95 - 2e-3  # exact: the infimum coverage is 1 - alpha
    assert np.allclose(lo, -hi[::-1], atol=2e-3)  # Lemma 2.1: L0(x1, x2) = -U0(n1 - x1, n2 - x2)


def test_h_function_improvement_of_agresti_min_matches_table_4():
    n = 5
    lo = np.array(
        [
            bk.diff_interval(a, n, b, n, 0.05, "agresti-min")[0]
            for a in range(n + 1)
            for b in range(n + 1)
        ]
    )
    hi = np.array(
        [
            bk.diff_interval(a, n, b, n, 0.05, "agresti-min")[1]
            for a in range(n + 1)
            for b in range(n + 1)
        ]
    )
    hist, fin = O.improve_table(n, n, lo, hi, 0.05, 0.002, 600)
    til = lambda iv: float((iv[1] - iv[0]).sum())  # noqa: E731
    assert til(hist[0]) == pytest.approx(34.6751, abs=1e-2)  # AM  C^I
    assert til(fin) == pytest.approx(34.5514, abs=2e-2)  # AM  C^IF
    assert (hist[0][0] >= lo - 2e-3).all() and (
        hist[0][1] <= hi + 2e-3
    ).all()  # a subset of the initial exact interval (grid tolerance)
    kernel = lambda a, b, c, d: (fin[0][a * (d + 1) + c], fin[1][a * (d + 1) + c])  # noqa: E731
    assert _icp(n, n, kernel, grid=120) >= 0.95 - 2e-3


def test_h_function_turns_the_approximate_hybrid_score_into_an_exact_interval():
    n = 5  # hybrid score has ICP 0.8315; Table 4: its final improved interval has ICP 0.95 and TIL 34.5952
    lo = np.array(
        [
            bk.diff_interval(a, n, b, n, 0.05, "newcombe")[0]
            for a in range(n + 1)
            for b in range(n + 1)
        ]
    )
    hi = np.array(
        [
            bk.diff_interval(a, n, b, n, 0.05, "newcombe")[1]
            for a in range(n + 1)
            for b in range(n + 1)
        ]
    )
    _, fin = O.improve_table(n, n, lo, hi, 0.05, 0.002, 600, max_iter=15)
    kernel = lambda a, b, c, d: (fin[0][a * (d + 1) + c], fin[1][a * (d + 1) + c])  # noqa: E731
    assert _icp(n, n, kernel, grid=120) >= 0.95 - 3e-3
    assert float((fin[1] - fin[0]).sum()) == pytest.approx(34.5952, abs=3e-2)
    # (the paper's one-step C^I of the hybrid score, 39.386, and its improved fiducial interval, 35.4354, are not reproduced:
    #  ours are 34.83 and 34.76; the converged hybrid-score and the Agresti-Min improvements agree with Table 4)


def test_mp_improvement_is_a_shorter_exact_subset_of_c0(mp55):
    lo, hi = mp55
    hist, fin = O.improve_table(5, 5, lo, hi, 0.05, 0.004, 300, max_iter=3)
    assert (hist[0][0] >= lo - 1e-9).all() and (hist[0][1] <= hi + 1e-9).all()
    assert (hist[0][1] - hist[0][0]).sum() < (hi - lo).sum()
    kernel = lambda a, b, c, d: (
        hist[0][0][a * (d + 1) + c],
        hist[0][1][a * (d + 1) + c],
    )  # noqa: E731
    assert _icp(5, 5, kernel, grid=120) >= 0.95 - 3e-3


def test_diff_interval_exposes_the_mp_methods_and_guards_their_cost():
    names = set(bk.list_diff_methods().method)
    assert {"mp", "mp-improved", "mp-final", "fiducial", "eo"} <= names
    with pytest.raises(ValueError):
        bk.diff_interval(7, 30, 1, 30, 0.05, "mp")  # 961 tables > the default max_cells
    with pytest.raises(ValueError):
        bk.diff_interval(3, 5, 1, 5, 0.05, "mp", berger_boos=0.001)


@pytest.mark.skipif(
    not os.environ.get("BINOMCIKIT_SLOW"), reason="~1 minute; set BINOMCIKIT_SLOW=1"
)
def test_cao_example_1_prednisone_versus_tamoxifen_mp_intervals():
    # (7, 18, 1, 18): C0 = [0.0540, 0.5605], C^I = [0.0544, 0.5552], C^IF = [0.0547, 0.5524]; the paper searches a 1e-4 grid, so
    # agreement is to ~1e-3 here (and the (5, 5) improvement of the MP interval, 34.44 in Table 4, is not reproduced: see the docs)
    n = 18
    lo, hi = O.optimal_table(n, n, 0.05, "mp", 0.001, 500)
    i = 7 * (n + 1) + 1
    assert (lo[i], hi[i]) == pytest.approx((0.0540, 0.5605), abs=1e-3)
    hist, fin = O.improve_table(n, n, lo, hi, 0.05, 0.001, 500, max_iter=5)
    assert (hist[0][0][i], hist[0][1][i]) == pytest.approx((0.0544, 0.5552), abs=1.5e-3)
    assert float((hist[0][1] - hist[0][0]).sum()) == pytest.approx(187.7542, abs=0.2)


# ------------------------------------------------------------------------------- Mohammed's EO
def test_eo_fig_9_intervals_and_the_d_equals_one_limit():
    # n1 = n2 = 20, alpha = 5 %
    assert bk.diff_interval(18, 20, 13, 20, 0.05, "eo") == pytest.approx(
        (-0.0594, 0.5155), abs=6e-5
    )  # d = 0.25
    assert bk.diff_interval(18, 20, 3, 20, 0.05, "eo") == pytest.approx(
        (0.4778, 0.8908), abs=6e-5
    )  # d = 0.75
    lo, hi = bk.diff_interval(
        20, 20, 0, 20, 0.05, "eo"
    )  # L3 = 0.8248 (not L1 = 0.8389) at the balanced d = 1 corner
    assert (lo, hi) == pytest.approx((0.8248, 1.0), abs=6e-5)


def _v_star_numeric(delta, n1, n2):
    q1 = np.linspace(max(0, delta), min(1, 1 + delta), 200001)
    q2 = q1 - delta
    return float((q1 * (1 - q1) / n1 + q2 * (1 - q2) / n2).max())


@pytest.mark.parametrize("n1,n2", [(20, 20), (15, 40), (60, 18)])
def test_eo_is_the_interval_where_the_difference_is_within_z_profiled_standard_deviations(n1, n2):
    z = stats.norm.isf(0.025)
    for x1, x2 in [(3, 1), (n1 // 2, n2 // 3), (n1, 0), (n1 - 2, n2 - 1)]:
        lo, hi = bk.diff_interval(x1, n1, x2, n2, 0.05, "eo")
        d = x1 / n1 - x2 / n2
        for delta in (
            lo,
            hi,
        ):  # the limits solve |d - delta| = z sqrt(max over the nuisance of the variance)
            assert abs(d - delta) == pytest.approx(
                z * np.sqrt(_v_star_numeric(delta, n1, n2)), abs=2e-5
            )
        assert lo <= d <= hi and -1 <= lo and hi <= 1


def test_eo_properties_corollary_4_and_remark_1():
    # depends on the data only through the difference d = x1/n1 - x2/n2: two tables with the same d give the same interval
    a = bk.diff_interval(10, 25, 6, 30, 0.05, "eo")
    b = bk.diff_interval(15, 25, 12, 30, 0.05, "eo")  # 0.4 - 0.2 = 0.2 = 0.6 - 0.4
    assert a == pytest.approx(b, abs=1e-12)
    # equivariance: relabelling the groups reverses the interval
    lo, hi = bk.diff_interval(18, 25, 7, 30, 0.05, "eo")
    lo2, hi2 = bk.diff_interval(7, 30, 18, 25, 0.05, "eo")
    assert (lo2, hi2) == pytest.approx((-hi, -lo), abs=1e-9)
    # nested in the confidence level and containing the Newcombe interval over most of the square
    narrow = bk.diff_interval(18, 25, 7, 30, 0.20, "eo")
    assert lo <= narrow[0] and narrow[1] <= hi
    assert bk.diff_interval(0, 5, 0, 5, 0.05, "eo") == pytest.approx(
        (-0.5268, 0.5268), abs=1e-4
    )  # never degenerate (Wald is)
    assert bk.diff_interval(0, 5, 0, 5, 0.05, "wald") == (0.0, 0.0)


def _exact_coverage(n1, n2, p1, p2, method):
    d = p1 - p2
    tot = 0.0
    for a in range(n1 + 1):
        for b in range(n2 + 1):
            lo, hi = bk.diff_interval(a, n1, b, n2, 0.05, method)
            if lo - 1e-12 <= d <= hi + 1e-12:
                tot += stats.binom.pmf(a, n1, p1) * stats.binom.pmf(b, n2, p2)
    return tot


# Table 2: exact coverage at n1 = n2 = 45 (p1, p2): R, EO (approx.), EO (exact), Wald, Newcombe
TABLE_2 = [
    ((0.5, 0.5), 1.000, 0.9500, 0.9554, 0.9517, 0.9549), ((0.7, 0.3), 1.000, 0.9500, 0.9503, 0.9433, 0.9498),
    ((0.9, 0.1), 1.000, 0.9500, 0.9499, 0.9445, 0.9322), ((0.4, 0.4), 1.021, 0.9545, 0.9596, 0.9424, 0.9514),
    ((0.5, 0.2), 1.053, 0.9611, 0.9645, 0.9457, 0.9483), ((0.3, 0.3), 1.091, 0.9675, 0.9716, 0.9452, 0.9495),
    ((0.2, 0.2), 1.250, 0.9857, 0.9879, 0.9458, 0.9553), ((0.8, 0.8), 1.250, 0.9857, 0.9879, 0.9458, 0.9553),
    ((0.1, 0.1), 1.667, 0.9989, 0.9990, 0.9408, 0.9664),
]  # fmt: skip


@pytest.mark.parametrize("row", TABLE_2, ids=lambda r: f"p={r[0]}")
def test_mohammed_table_2_exact_coverage_and_the_normal_approximation(row):
    (p1, p2), R, approx, eo, wald, newc = row
    got = [_exact_coverage(45, 45, p1, p2, m) for m in ("eo", "wald", "newcombe")]
    assert got == pytest.approx([eo, wald, newc], abs=6e-5)
    # Theorem 2: under the normal approximation the coverage is 2 Phi(z R) - 1 with R^2 = V* / V
    z = stats.norm.isf(0.025)
    delta = p1 - p2
    n = 45
    v = p1 * (1 - p1) / n + p2 * (1 - p2) / n
    v_star = (
        (2 * n) / (4 * n * n) - delta**2 / (2 * n) if abs(delta) <= 1.0 else np.nan
    )  # balanced: edge value is 1
    assert np.sqrt(v_star / v) == pytest.approx(R, abs=6e-4)
    assert 2 * stats.norm.cdf(z * R) - 1 == pytest.approx(approx, abs=6e-4)
    assert eo >= 0.95 - 1e-3  # EO does not under-cover at these pairs


# Table 3: (mean, min, max, RMSE, share of grid points closest to nominal) over a grid of parameter pairs
TABLE_3 = {
    (20, "eo"): (0.9627, 0.9335, 0.9832, 0.0181, 0.10), (20, "wald"): (0.9343, 0.9192, 0.9460, 0.0174, 0.00),
    (20, "newcombe"): (0.9464, 0.9295, 0.9575, 0.0055, 0.90),
    (45, "eo"): (0.9620, 0.9438, 0.9978, 0.0175, 0.20), (45, "wald"): (0.9431, 0.9161, 0.9512, 0.0080, 0.12),
    (45, "newcombe"): (0.9489, 0.9337, 0.9634, 0.0043, 0.68),
}  # fmt: skip


@pytest.mark.parametrize("n,lo_p,hi_p,step", [(20, 0.25, 0.75, 0.05), (45, 0.12, 0.88, 0.04)])
def test_mohammed_table_3_summary_of_exact_coverage(n, lo_p, hi_p, step):
    ps = np.round(np.arange(lo_p, hi_p + 1e-9, step), 10)
    methods = ("eo", "wald", "newcombe")
    iv = {
        m: np.array(
            [[bk.diff_interval(a, n, b, n, 0.05, m) for b in range(n + 1)] for a in range(n + 1)]
        )
        for m in methods
    }
    cov = {m: [] for m in methods}
    for p1 in ps:
        w1 = stats.binom.pmf(np.arange(n + 1), n, p1)
        for p2 in ps:
            W = w1[:, None] * stats.binom.pmf(np.arange(n + 1), n, p2)[None, :]
            for m in methods:
                inside = (iv[m][:, :, 0] - 1e-12 <= p1 - p2) & (p1 - p2 <= iv[m][:, :, 1] + 1e-12)
                cov[m].append(float((W * inside).sum()))
    cov = {m: np.array(v) for m, v in cov.items()}
    closest = np.argmin(np.stack([np.abs(cov[m] - 0.95) for m in methods]), axis=0)
    for k, m in enumerate(methods):
        c = cov[m]
        got = (c.mean(), c.min(), c.max(), np.sqrt(np.mean((c - 0.95) ** 2)))
        assert got == pytest.approx(TABLE_3[(n, m)][:4], abs=6e-4), (n, m)
        assert np.mean(closest == k) == pytest.approx(TABLE_3[(n, m)][4], abs=6e-3), (
            n,
            m,
        )  # printed to two decimals
