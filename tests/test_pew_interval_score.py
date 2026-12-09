"""Prior expected width (Yang, Kang & Puza 2023) and the interval score (Hofer & Held 2022).

* Yang et al., J. Biopharm. Stat., Tables 1 and 2: the PEW of six intervals under five Beta priors, n = 20 and 10,
  at 90 % and 95 % (read from the page images). The optimal-TF and BCH columns are not ours and are not tested.
* Hofer & Held, arXiv:2207.03199, eq. (1) (the score) and Table 1 (the COVID self-test intervals).
"""

import numpy as np
import pytest
from scipy import integrate, stats

import binomcikit as bk
from binomcikit.ext import criteria as C

PRIORS = [(1, 1), (0.5, 0.5), (2, 2), (10, 10), (2, 10)]
# (n, alpha) -> method -> PEW under the five priors
# fmt: off
PEW = {
    (20, 0.10): {
        "exact": [.317, .276, .348, .379, .285], "blaker": [.298, .257, .328, .359, .265],
        "modified-wilson": [.276, .240, .303, .330, .249], "midp": [.283, .243, .313, .343, .252],
        "jeffreys": [.273, .230, .304, .334, .241], "agresti-coull": [.284, .251, .308, .332, .259]},
    (20, 0.05): {
        "exact": [.366, .319, .401, .436, .329], "blaker": [.345, .302, .377, .411, .311],
        "modified-wilson": [.327, .288, .355, .384, .297], "midp": [.335, .289, .369, .403, .299],
        "jeffreys": [.323, .275, .358, .393, .286], "agresti-coull": [.337, .303, .362, .387, .311]},
    (10, 0.10): {
        "exact": [.448, .402, .483, .521, .408], "blaker": [.417, .375, .447, .477, .385],
        "modified-wilson": [.377, .338, .406, .436, .346], "midp": [.393, .348, .428, .465, .355],
        "jeffreys": [.368, .320, .404, .442, .328], "agresti-coull": [.389, .356, .414, .439, .362]},
    (10, 0.05): {
        "exact": [.509, .460, .547, .588, .466], "blaker": [.476, .431, .509, .541, .442],
        "modified-wilson": [.442, .402, .471, .501, .410], "midp": [.461, .412, .499, .539, .419],
        "jeffreys": [.433, .380, .472, .515, .389], "agresti-coull": [.456, .424, .481, .505, .431]},
}
# fmt: on


@pytest.mark.parametrize("key", sorted(PEW))
def test_yang_et_al_tables_1_and_2(key):
    n, alpha = key
    for method, printed in PEW[key].items():
        got = [bk.prior_expected_width(n, alpha, method, a, b) for a, b in PRIORS]
        np.testing.assert_allclose(got, printed, atol=6e-4, err_msg=f"{method} n={n} alpha={alpha}")


def test_pew_under_a_uniform_prior_is_the_mean_width_over_x():
    lo, hi = bk.limits(15, 0.05, "wilson")
    assert bk.prior_expected_width(15, 0.05, "wilson") == pytest.approx(np.mean(hi - lo), abs=1e-12)


def test_pew_matches_numerical_integration_of_expected_width():
    n, a, b = 12, 2.0, 5.0
    lo, hi = bk.limits(n, 0.05, "wilson")
    k = np.arange(n + 1)
    f = lambda t: (stats.binom.pmf(k, n, t) * (hi - lo)).sum() * stats.beta.pdf(
        t, a, b
    )  # noqa: E731
    assert bk.prior_expected_width(n, 0.05, "wilson", a, b) == pytest.approx(
        integrate.quad(f, 0, 1, limit=200)[0], abs=1e-9
    )


def test_interval_score_definition():
    # (u - l) + (2/alpha) * distance outside, either side
    assert C.interval_score(0.2, 0.6, 0.4, 0.05) == pytest.approx(0.4)
    assert C.interval_score(0.2, 0.6, 0.1, 0.05) == pytest.approx(0.4 + 40 * 0.1)
    assert C.interval_score(0.2, 0.6, 0.9, 0.10) == pytest.approx(0.4 + 20 * 0.3)
    np.testing.assert_allclose(
        C.interval_score([0.2, 0.2], [0.6, 0.6], [0.4, 0.1], 0.05), [0.4, 4.4]
    )


@pytest.mark.parametrize("method", ["wilson", "exact", "jeffreys", "wald"])
@pytest.mark.parametrize(
    "weight,prior", [("uniform", (1, 1)), ("jeffreys", (0.5, 0.5)), ((2, 5), (2, 5))]
)
def test_integrated_interval_score_closed_form_equals_quadrature(method, weight, prior):
    n, alpha = 15, 0.05
    lo, hi = bk.limits(n, alpha, method)
    cuts = sorted({0.0, 1.0, *lo.tolist(), *hi.tolist()})
    f = lambda t: C.expected_interval_score(n, [t], alpha, method)[0] * stats.beta.pdf(
        t, *prior
    )  # noqa: E731
    want = sum(
        integrate.quad(f, u, v, limit=200)[0] for u, v in zip(cuts[:-1], cuts[1:]) if v - u > 1e-12
    )
    assert bk.integrated_interval_score(n, alpha, method, weight) == pytest.approx(want, abs=1e-6)


def test_interval_score_ranks_as_hofer_and_held_report():
    ms = ["wald", "wilson", "exact", "midp", "jeffreys", "blaker"]
    uni = {m: bk.integrated_interval_score(20, 0.05, m, "uniform") for m in ms}
    jef = {m: bk.integrated_interval_score(20, 0.05, m, "jeffreys") for m in ms}
    assert min(ms, key=uni.get) == "wilson"  # uniform weight: Wilson (or uniform-prior Bayes) wins
    assert min(ms, key=jef.get) == "jeffreys"  # weight on the extremes: Jeffreys wins
    assert uni["wald"] == max(uni.values()) and jef["wald"] == max(jef.values())  # Wald is worst


def test_covid_self_test_intervals_of_hofer_and_held_table_1():
    # sensitivity 29/39, specificity 246/248 (Lindner et al.), 95 % CIs as printed
    assert bk.interval(29, 39, 0.05, "wilson") == pytest.approx((0.589, 0.854), abs=6e-4)
    assert bk.interval(246, 248, 0.05, "wilson") == pytest.approx((0.971, 0.998), abs=6e-4)
    assert bk.interval(29, 39, 0.05, "exact") == pytest.approx((0.579, 0.870), abs=6e-4)
    assert bk.interval(246, 248, 0.05, "exact") == pytest.approx((0.971, 0.999), abs=6e-4)
    lo, hi = bk.interval(29, 39, 0.05, "wald")
    assert (lo, hi) == pytest.approx((0.607, 0.881), abs=6e-4)


def test_recommend_carries_and_sorts_by_the_new_criteria():
    ms = ["wald", "wilson", "exact", "jeffreys"]
    r = bk.recommend(20, 0.05, by="pew", methods=ms)
    assert {"pew", "interval_score", "interval_score_jeffreys"} <= set(r.columns)
    ok = r[r.adequate]
    assert ok.pew.is_monotonic_increasing and r.iloc[-1].method == "Wald"  # inadequate Wald last
    assert r.set_index("method").loc["Clopper-Pearson", "pew"] == pytest.approx(
        bk.prior_expected_width(20, 0.05, "exact"), abs=1e-12
    )
    s = bk.recommend(20, 0.05, by="interval_score", methods=ms)
    assert s[s.adequate].interval_score.is_monotonic_increasing
    assert bk.recommend(20, 0.05, by="pew", methods=["exact"], prior=(2, 10)).pew[
        0
    ] == pytest.approx(bk.prior_expected_width(20, 0.05, "exact", 2, 10), abs=1e-12)


def test_errors():
    with pytest.raises(ValueError):
        bk.prior_expected_width(10, 0.05, "wilson", 0, 1)
    with pytest.raises(ValueError):
        bk.integrated_interval_score(10, 0.05, "wilson", "flat")
    with pytest.raises(ValueError):
        bk.recommend(10, 0.05, by="elegance")
    with pytest.raises(ValueError):
        bk.recommend(10, 0.05, methods=["wilson"], prior=(-1, 1))
