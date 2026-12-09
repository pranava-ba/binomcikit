"""The public functions accept the number types people actually have.

Counts usually arrive as numpy or pandas scalars (``df["ok"].sum()``, ``np.int64``), and sometimes as
whole-number floats. All of them must behave exactly like Python ints; a NaN level must be rejected, not
silently computed.
"""

import numpy as np
import pandas as pd
import pytest

import binomcikit as bk

INT_TYPES = [int, np.int64, np.int32, np.int16, np.uint8, float, np.float64, np.float32]


@pytest.mark.parametrize("t", INT_TYPES)
def test_ci_accepts_any_integer_like_x_and_n(t):
    want = bk.ci(3, 20, method="wilson")
    got = bk.ci(t(3), t(20), method="wilson")
    pd.testing.assert_frame_equal(got.reset_index(drop=True), want.reset_index(drop=True))


@pytest.mark.parametrize("t", INT_TYPES)
def test_n_only_functions_accept_any_integer_like_n(t):
    for f in (bk.ciwd, bk.cisc, bk.cias, bk.cilr, bk.citw, bk.cilt, bk.ciex, bk.ciblaker):
        args = (t(10), 0.05) if f is not bk.ciex else (t(10), 0.05, 0.5)
        assert len(f(*args)) == 11


@pytest.mark.parametrize("t", [int, np.int64, np.int32, float, np.float64])
def test_adjusted_functions_accept_whole_number_h(t):
    for f in (bk.ciawd, bk.cialr, bk.ciasc, bk.ciatw, bk.cialt, bk.ciaas):
        assert len(f(10, 0.05, t(2))) == 11


def test_fractional_h_is_still_rejected_everywhere_it_is_integral():
    for f in (bk.cialr,):
        with pytest.raises(ValueError):
            f(10, 0.05, 2.5)


def test_numpy_scalars_in_the_evaluation_families():
    r = bk.covpwd(np.int64(10), 0.05, np.float64(1), np.int64(1), 0.9, 0.99, seed=1)
    assert 0 <= r.iloc[0]["mcp"] <= 1
    assert bk.errwd(np.int64(10), 0.05, np.float64(0.3), -2).shape[0] == 1


def test_pandas_sums_work():
    s = pd.Series([1, 0, 1, 1, 0, 1])
    lo, hi = bk.interval(s.sum(), s.size, 0.05, "wilson")
    assert 0 < lo < hi < 1
    df = pd.DataFrame({"ok": [3, 4], "n": [10, 10]})
    assert len(bk.ci(df["ok"].sum(), df["n"].sum())) == 1


@pytest.mark.parametrize("bad", [float("nan"), -0.1, 1.1, float("inf")])
def test_alpha_outside_unit_interval_or_nan_is_rejected(bad):
    for call in (
        lambda: bk.ci(3, 20, alpha=bad),
        lambda: bk.ciwd(20, bad),
        lambda: bk.limits(20, bad, "wilson"),
        lambda: bk.interval(3, 20, bad, "wilson"),
        lambda: bk.cilr(20, bad, 1) if False else bk.cilr(20, bad),
    ):
        with pytest.raises(ValueError):
            call()


def test_non_integer_n_and_out_of_range_x_are_rejected():
    with pytest.raises(ValueError):
        bk.ci(3, 20.5)
    with pytest.raises(ValueError):
        bk.ci(21, 20)
    with pytest.raises(ValueError):
        bk.ci(-1, 20)
    with pytest.raises(ValueError):
        bk.ci(0, 0)
