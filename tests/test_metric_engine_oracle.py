"""Independent oracle for the evaluation families (coverage, expected length, error, p-confidence).

The four families (``covp*``, ``length*``/``expl*``, ``err*``, ``pcopbi*``) each have ~20 functions that differ
only in *which interval's limits* they evaluate (base, adjusted ``a*``, continuity-corrected ``c*``, Bayesian, Blaker, ...).
The risk is wiring: a function that evaluates the wrong limits, takes the wrong tuning argument, or reads the wrong
column. Every function is therefore compared here with a brute-force implementation written straight from the
definition, using only ``scipy.stats.binom`` and the limits of the *matching* ``ci*`` function.
"""

import numpy as np
import pytest
import scipy.stats as stats

import binomcikit as bk

N = 12
ALP = 0.05
H = 2  # adjustment for the a* methods
C = 0.5 / N  # continuity correction for the c* methods
A1, A2 = 1.5, 0.5  # Beta prior of the Bayesian interval
HA, HB = 2.0, 3.0  # Beta(a, b) distribution of the hypothetical p
T1, T2 = 0.93, 0.97
PHI, F = 0.4, -2.0
SEED = 11

# suffix -> (ci function, tuning kind). Tuning kinds: None, "h" (adjusted), "c" (continuity), "ba" (Beta prior)
METHODS = {
    "wd": ("ciwd", None),
    "sc": ("cisc", None),
    "as": ("cias", None),
    "lr": ("cilr", None),
    "tw": ("citw", None),
    "lt": ("cilt", None),
    "blaker": ("ciblaker", None),
    "awd": ("ciawd", "h"),
    "asc": ("ciasc", "h"),
    "aas": ("ciaas", "h"),
    "alr": ("cialr", "h"),
    "atw": ("ciatw", "h"),
    "alt": ("cialt", "h"),
    "cwd": ("cicwd", "c"),
    "csc": ("cicsc", "c"),
    "cas": ("cicas", "c"),
    "clt": ("ciclt", "c"),
    "ctw": ("cictw", "c"),
    "ba": ("ciba", "ba"),
}


def limits_of(suffix):
    """Lower and upper limits (length n + 1) of the interval a metric function is supposed to evaluate."""
    fn, kind = METHODS[suffix]
    f = getattr(bk, fn)
    if kind is None:
        df = f(N, ALP)
    elif kind == "h":
        df = f(N, ALP, H)
    elif kind == "c":
        df = f(N, ALP, C)
    else:
        df = f(N, ALP, A1, A2)
    cols = [c for c in df.columns if c[0] in "LU" and c not in ("LABB", "UABB")]
    return df[cols[0]].to_numpy(float), df[cols[1]].to_numpy(float)


def hypothetical_p():
    return np.sort(np.random.default_rng(SEED).beta(HA, HB, 5000))


# ---------------------------------------------------------------- oracles from the definitions
def oracle_coverage(lo, hi):
    hp = hypothetical_p()
    x = np.arange(N + 1)
    cp = np.array([float(np.sum(stats.binom.pmf(x, N, p) * ((lo <= p) & (p <= hi)))) for p in hp])
    return dict(
        mcp=cp.mean(),
        micp=cp.min(),
        RMSE_N=np.sqrt(np.mean((cp - (1 - ALP)) ** 2)),
        RMSE_M=np.sqrt(np.mean((cp - cp.mean()) ** 2)),
        RMSE_MI=np.sqrt(np.mean((cp - cp.min()) ** 2)),
        tol=100.0 * np.sum((cp > T1) & (cp < T2)) / cp.size,
    )


def oracle_length(lo, hi):
    hp = hypothetical_p()
    x = np.arange(N + 1)
    ln = hi - lo
    ew = np.array([float(np.sum(stats.binom.pmf(x, N, p) * ln)) for p in hp])
    m, sd = ew.mean(), ew.std(ddof=1)
    return dict(
        sumLen=ln.sum(), explMean=m, explSD=sd, explMax=ew.max(), explLL=m - sd, explUL=m + sd
    )


def oracle_error(lo, hi):
    out = [(PHI < lo[x]) or (PHI > hi[x]) for x in range(N + 1)]
    mass = sum(stats.binom.pmf(x, N, PHI) for x in range(N + 1) if out[x])
    delalp = round((ALP - mass) * 100, 2)
    return dict(
        delalp=delalp,
        theta=round(100.0 * sum(out) / (N + 1), 2),
        Fail_Pass="failure" if delalp < F else "success",
    )


def oracle_pconf(lo, hi):
    xs = np.arange(1, N)
    pconf, pbias = [], []
    for x in xs:
        a = 2 * (stats.binom.sf(x, N, lo[x]) + stats.binom.pmf(x, N, lo[x]))
        b = 2 * stats.binom.cdf(x, N, hi[x])
        pconf.append((1 - max(a, b)) * 100)
        pbias.append(max(0.0, abs(a - b)) * 100)
    return dict(x1=xs, pconf=np.array(pconf), pbias=np.array(pbias))


def call(family, suffix):
    """Call the metric function for ``suffix`` with the right tuning arguments."""
    _, kind = METHODS[suffix]
    hp = dict(a=HA, b=HB)
    if family == "covp":
        f = getattr(bk, "covp" + suffix)
        t = dict(t1=T1, t2=T2, seed=SEED)
        if kind is None:
            return f(N, ALP, **hp, **t)
        if kind == "h":
            return f(N, ALP, H, **hp, **t)
        if kind == "c":
            return f(N, ALP, C, **hp, **t)
        return f(N, ALP, HA, HB, T1, T2, A1, A2, seed=SEED)
    if family == "length":
        f = getattr(bk, "length" + suffix)
        if kind is None:
            return f(N, ALP, **hp, seed=SEED)
        if kind == "h":
            return f(N, ALP, H, **hp, seed=SEED)
        if kind == "c":
            return f(N, ALP, C, **hp, seed=SEED)
        return f(N, ALP, HA, HB, A1, A2, seed=SEED)
    if family == "err":
        f = getattr(bk, "err" + suffix)
        if kind is None:
            return f(N, ALP, PHI, F)
        if kind == "h":
            return f(N, ALP, H, PHI, F)
        if kind == "c":
            return f(N, ALP, PHI, C, F)
        return f(N, ALP, PHI, F, A1, A2)
    f = getattr(bk, "pcopbi" + suffix)
    if kind is None:
        return f(N, ALP)
    if kind == "h":
        return f(N, ALP, H)
    if kind == "c":
        return f(N, ALP, C)
    return f(N, ALP, A1, A2)


def present(family, suffix):
    return hasattr(
        bk, {"covp": "covp", "length": "length", "err": "err", "pconf": "pcopbi"}[family] + suffix
    )


CASES = [(fam, s) for fam in ("covp", "length", "err", "pconf") for s in METHODS if present(fam, s)]


def test_every_method_has_a_function_in_every_family():
    # 19 interval variants x 4 families; nothing silently missing
    assert len(CASES) == 4 * len(METHODS)


@pytest.mark.parametrize("family,suffix", CASES)
def test_metric_function_matches_brute_force_from_the_matching_limits(family, suffix):
    lo, hi = limits_of(suffix)
    got = call(family, suffix)
    if family == "covp":
        want, row = oracle_coverage(lo, hi), got.iloc[0]
        for k, v in want.items():
            assert row[k] == pytest.approx(v, rel=1e-9, abs=1e-12), k
    elif family == "length":
        want, row = oracle_length(lo, hi), got.iloc[0]
        for k, v in want.items():
            assert row[k] == pytest.approx(v, rel=1e-9, abs=1e-12), k
    elif family == "err":
        want, row = oracle_error(lo, hi), got.iloc[0]
        assert row["delalp"] == pytest.approx(want["delalp"], abs=1e-9)
        assert row["theta"] == pytest.approx(want["theta"], abs=1e-9)
        assert row["Fail_Pass"] == want["Fail_Pass"]
    elif suffix == "ba":
        # the Bayesian p-confidence reports both the equal-tailed (Q) and the HPD (H) interval
        df = bk.ciba(N, ALP, A1, A2)
        for tag in ("Q", "H"):
            want = oracle_pconf(df["LBA" + tag].to_numpy(float), df["UBA" + tag].to_numpy(float))
            np.testing.assert_allclose(
                got["pconf" + tag].to_numpy(), want["pconf"], rtol=1e-9, atol=1e-9
            )
            np.testing.assert_allclose(
                got["pbias" + tag].to_numpy(), want["pbias"], rtol=1e-9, atol=1e-9
            )
    else:
        want = oracle_pconf(lo, hi)
        np.testing.assert_allclose(got["x1"].to_numpy(), want["x1"])
        np.testing.assert_allclose(got["pconf"].to_numpy(), want["pconf"], rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(got["pbias"].to_numpy(), want["pbias"], rtol=1e-9, atol=1e-9)


@pytest.mark.parametrize("family", ["covp", "length", "err", "pconf"])
def test_general_functions_equal_the_matching_method_functions(family):
    # the *gen functions take explicit limits; given Wilson's limits they must reproduce the Wilson function
    lo, hi = limits_of("sc")
    hp = hypothetical_p()
    if family == "covp":
        a = bk.covpgen(N, lo, hi, ALP, hp, T1, T2).iloc[0]
        b = call("covp", "sc").iloc[0]
        assert a.to_dict() == pytest.approx(b.to_dict())
    elif family == "length":
        a = bk.lengthgen(N, lo, hi, hp).iloc[0]
        b = call("length", "sc").iloc[0]
        assert a.to_dict() == pytest.approx(b.to_dict())
    elif family == "err":
        a = bk.errgen(N, lo, hi, ALP, PHI, F).iloc[0]
        b = call("err", "sc").iloc[0]
        assert a["delalp"] == pytest.approx(b["delalp"]) and a["theta"] == pytest.approx(b["theta"])
    else:
        a, b = bk.pcopbigen(N, lo, hi), call("pconf", "sc")
        np.testing.assert_allclose(a["pconf"], b["pconf"])


def test_the_all_functions_are_rows_of_the_single_method_functions():
    # covpall / lengthall / errall / pcopbiall bundle the six base methods
    six = ["wd", "as", "lr", "sc", "tw", "lt"]
    cov = bk.covpall(N, ALP, HA, HB, T1, T2, seed=SEED)
    want = np.array([call("covp", s).iloc[0][["mcp", "micp"]].to_numpy(float) for s in six])
    got = cov[["mcp", "micp"]].to_numpy(float)
    assert sorted(map(tuple, np.round(got, 10))) == sorted(map(tuple, np.round(want, 10)))
    ln = bk.lengthall(N, ALP, HA, HB, seed=SEED)
    want = sorted(round(float(call("length", s).iloc[0]["explMean"]), 10) for s in six)
    assert sorted(np.round(ln["explMean"].to_numpy(float), 10)) == want


def test_oracle_itself_is_sane():
    # Clopper-Pearson-like guarantee: Blaker coverage never below nominal; Wald dips below
    lo, hi = limits_of("blaker")
    assert oracle_coverage(lo, hi)["micp"] >= 1 - ALP - 1e-9
    lo, hi = limits_of("wd")
    assert oracle_coverage(lo, hi)["micp"] < 1 - ALP - 0.05
