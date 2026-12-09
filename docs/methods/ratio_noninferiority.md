---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Risk ratio, odds ratio, non-inferiority and equivalence

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


{doc}`two_proportions` gives intervals for the *difference* of two independent proportions. This page adds the other two
effect measures — the **risk ratio** $p_1/p_2$ and the **odds ratio** — and the hypothesis tests that clinical trials and model
comparisons need: **non-inferiority**, **equivalence**, and a **stratified** (Mantel–Haenszel) analysis.

```{code-cell} python
import binomcikit as bk

bk.effect_measures(7, 34, 1, 34).round(3)       # the 7/34 versus 1/34 table of Fagerland et al. (2011)
```

## Use it

### Intervals

```{code-cell} python
for name, f in [("risk ratio", bk.risk_ratio_interval), ("odds ratio", bk.odds_ratio_interval)]:
    for m in (["score", "katz"] if name == "risk ratio" else ["score", "woolf", "exact"]):
        lo, hi = f(7, 34, 1, 34, 0.05, m)
        print(f"{name:11s} {m:6s} [{lo:.3f}, {hi:.3f}]")
```

| `method=` | Risk ratio | Odds ratio |
|---|---|---|
| `"score"` | Miettinen & Nurminen's chi-square function (Koopman's interval) | the same construction (Cornfield's interval, without the continuity correction) |
| `"katz"` / `"woolf"` | $\exp\{\log\hat{RR}\pm z\sqrt{(1-r_1)/c_1+(1-r_0)/c_0}\}$ | $\exp\{\log\hat{OR}\pm z\sqrt{1/a+1/b+1/c+1/d}\}$ (½ added to every cell when one is zero) |
| `"exact"` | — | the conditional (Fisher) exact interval |

Reach for `"score"` by default: it is defined at **zero cells**, never collapses, and is coherent with the matching test. The log
intervals can fail badly — Miettinen & Nurminen's own example, 10/10 against 20/20, gives Katz an interval of exactly
$[1.00, 1.00]$ although values either side of 1 are plainly consistent with the data, where the score interval is
$[0.72, 1.20]$:

```{code-cell} python
print("Katz :", bk.risk_ratio_interval(10, 10, 20, 20, 0.05, "katz"))
print("score:", tuple(round(v, 3) for v in bk.risk_ratio_interval(10, 10, 20, 20, 0.05, "score")))
print("no events in the control group:", bk.risk_ratio_interval(5, 10, 0, 10), " (upper limit is infinite)")
```

### Non-inferiority and equivalence

A **non-inferiority** test asks whether a treatment is *not worse than a control by more than a margin*. With a success outcome that is
$H_0\colon p_1-p_2\le-\Delta$ against $H_1\colon p_1-p_2>-\Delta$; Farrington & Manning (1990) test it with the score statistic whose
variance is evaluated at the maximum-likelihood estimates restricted to the null.

```{code-cell} python
r = bk.noninferiority_test(82, 100, 85, 100, margin=-0.10)   # 82% vs 85%, margin 10 points
print(f"n = 100: z = {r['statistic']:.2f}, p = {r['p_value']:.3f}")
r = bk.noninferiority_test(82, 400, 85, 400, margin=-0.10)
print(f"n = 400: z = {r['statistic']:.2f}, p = {r['p_value']:.4f}")
```

`measure="ratio"` (margin below 1, e.g. 0.9) and `measure="odds-ratio"` work the same way, and `alternative="less"` flips the direction
(for an outcome where lower is better). `method="mn"` applies Miettinen & Nurminen's $S/(S-1)$ variance factor, so the
test matches the `"miettinen-nurminen"` interval exactly; the default `"mee"` is Farrington & Manning's.

**Equivalence** is two one-sided tests (TOST): the treatments are equivalent within $[-\Delta,\Delta]$ if *both* $H_0\colon\theta\le-\Delta$ and
$H_0\colon\theta\ge\Delta$ are rejected, and the p-value is the larger of the two.

```{code-cell} python
r = bk.equivalence_test(400, 1000, 392, 1000, -0.05, 0.05)
print({k: round(v, 4) for k, v in r.items()})
lo, hi = bk.diff_interval(400, 1000, 392, 1000, 0.10, "mee")
print(f"the 90% score interval ({lo:.4f}, {hi:.4f}) lies inside (-0.05, 0.05):", -0.05 < lo and hi < 0.05)
```

By score-test duality the TOST rejects at level α exactly when the $(1-2\alpha)$ score interval lies inside the margins — checked in the tests across a
grid of tables and margins. This is the construction behind PropTestR's `equivalence_2prop` and `farrington_manning`.

### Stratified analysis

When the groups must be compared within strata (centres, age bands, prompt categories), `bk.mantel_haenszel(x1, n1, x2, n2)` takes one entry per
stratum and returns the Cochran–Mantel–Haenszel test of no association, the Mantel–Haenszel pooled odds ratio with its Robins–Breslow–Greenland interval, and the
pooled risk ratio with its Greenland–Robins interval:

```{code-cell} python
x1, n1 = [80, 70, 90], [100, 100, 100]
x2, n2 = [70, 65, 85], [100, 100, 100]
r = bk.mantel_haenszel(x1, n1, x2, n2)
print(f"CMH chi-square = {r['chi2']:.3f} (p = {r['p_value']:.4f});  pooled OR = {r['odds_ratio']:.3f} "
      f"({r['or_lower']:.3f}, {r['or_upper']:.3f});  pooled RR = {r['risk_ratio']:.3f}")
r["strata"]
```

## Understand it

**Restricted maximum likelihood.** For a hypothesised $\theta_0$ (a difference, ratio or odds ratio) the two rates are not free: $p_1$ is tied to $p_2$ by
$\theta_0$. Miettinen & Nurminen (1985) estimate the pair by maximum likelihood *under that constraint* — a quadratic whose root is closed-form
(their appendix I) — and put the *restricted* estimates, not the observed rates, into the variance of the score. For the risk ratio the likelihood
equation is $A\tilde R_0^2+B\tilde R_0+C=0$ with $A=S\,RR$, $B=-(S_1RR+c_1+S_0+c_0RR)$, $C=c$ ($S_i$ the sample sizes, $c_i$ the event counts), and
the chi-square function is
$$\frac{(r_1-RR\,r_0)^2}{[\tilde R_1(1-\tilde R_1)/S_1+RR^2\tilde R_0(1-\tilde R_0)/S_0]\,S/(S-1)},\qquad \tilde R_1=RR\,\tilde R_0 .$$

For the odds ratio the margins are ancillary, the expected cell count solves a quadratic, and the same construction gives Cornfield's interval minus its
continuity correction. The interval is the set of $\theta_0$ the test does not reject, so **interval and test are coherent**: at $\theta_0=1$ all three
chi-square functions (difference, ratio, odds ratio) reduce to the *same* null chi-square, a fact the tests assert on six tables.

**Why the log intervals fail.** Katz's and Woolf's intervals use the variance at the *observed* rates and a log transformation, so they are undefined at zero
cells and, as above, can be degenerate when a rate is 0 or 1. The score intervals have neither problem.

**Dualities.** A non-inferiority test at margin $\Delta$ is the same as asking whether the lower limit of the one-sided $(1-\alpha)$ score interval exceeds $-\Delta$; the
tests verify that the limits of `diff_interval(..., "mee")` and `("miettinen-nurminen")` are exactly the margins at which `noninferiority_test` returns $z=\pm1.96$.

### Verified against

* **Miettinen & Nurminen (1985), examples 5 and 6:** the risk-ratio limits for 10/10 against 20/20 (score 0.72 to 1.20, restricted rates 0.72/1.00 and 1.00/0.83 at the
  limits; Katz 1.00 to 1.00) and the statement that all three chi-square functions share one null value.
* **Independent software:** the score intervals for the risk ratio and the odds ratio agree with `statsmodels.stats.proportion.confint_proportions_2indep` to four
  decimals on six tables, the exact odds-ratio interval with `scipy.stats.contingency.odds_ratio` (including zero cells), the Farrington–Manning statistic with a
  numerical restricted-likelihood optimisation, and the Mantel–Haenszel odds ratio, its interval and the CMH test (with and without continuity correction) with
  `statsmodels`' `StratifiedTable`. The pooled risk-ratio interval equals Katz's for one stratum.
* **Not verified against a printed value:** the Greenland–Robins pooled risk-ratio interval for several strata (`statsmodels` offers only its point estimate) and the
  Farrington–Manning *ratio* and *odds-ratio* statistics (they use the Miettinen–Nurminen quadratics above); Farrington & Manning (1990) itself is not in `research/`.

## References

Miettinen & Nurminen (1985), *Statist. Med.* 4, 213–226 · Farrington & Manning (1990), *Test statistics and sample size formulae for comparative binomial trials with null hypothesis of non-zero
risk difference or non-unity relative risk*, *Statist. Med.* 9, 1447–1454 (as cited by `PropTestR`; not in `research/`) · Katz, Baptista, Azen & Pike (1978), *Obtaining confidence intervals for the risk ratio in cohort
studies*, *Biometrics* 34, 469–474 · Woolf (1955), *Ann. Human Genet.* 19, 251–253 · Cornfield (1956), in *Proc. Third Berkeley Symposium* 4, 135–148 · Mantel & Haenszel (1959),
*J. Natl. Cancer Inst.* 22, 719–748 · Rajendran & Aaradhana (2026), `PropTestR` 1.0.0 (CRAN), which names Koopman's risk-ratio interval. The Robins–Breslow–Greenland and Greenland–Robins
variance estimators are those of `statsmodels`' `StratifiedTable` and Greenland & Robins (1985), *Biometrics* 41 (the last citation from memory, to be confirmed).
