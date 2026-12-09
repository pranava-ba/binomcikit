---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Two paired proportions

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


When the **same** subjects are measured twice — before and after a treatment, two diagnostic tests on the same patients, two
models on the same test questions — the two success proportions are *paired* and the independent-samples intervals of
{doc}`two_proportions` do not apply. The data are a 2 × 2 table:

| | second succeeds | second fails |
|---|---|---|
| **first succeeds** | $n_{11}$ | $n_{12}$ |
| **first fails** | $n_{21}$ | $n_{22}$ |

Both marginals are estimated from the *same* $n=n_{11}+n_{12}+n_{21}+n_{22}$ subjects, and $H_0\colon p_{1\cdot}=p_{\cdot1}$ is equivalent to
$H_0\colon p_{12}=p_{21}$: only the **discordant** pairs $n_{12}$ and $n_{21}$ speak about a difference — though how much the
concordant pairs matter depends on the method.

## Use it

```{code-cell} python
import binomcikit as bk

# the paper's example: dobutamine echocardiography vs myocardial perfusion scintigraphy, sensitivities
tab = (152, 17, 7, 36)                      # n11, n12, n21, n22
print(bk.paired_test(*tab, "mcnemar"))
print(bk.paired_test(*tab, "mid-p"))
bk.paired_tests(*tab).round(4)
```

`bk.paired_table(first, second)` builds the table from two vectors of success indicators. `bk.paired_test(..., method=)` returns the
statistic and the two-sided p-value; `bk.paired_tests` runs every method at once.

| `method=` (abbreviation) | What it is |
|---|---|
| `"exact"` (CET) | the **conditional exact** test: $n_{12}\mid n_{12}+n_{21}\sim\mathrm{Bin}(n',\tfrac12)$ under $H_0$ — conservative |
| `"mid-p"` (MidpT) | the conditional exact test with half of the observed point probability removed — the pragmatic default |
| `"mcnemar"` (MT) | $(n_{12}-n_{21})^2/(n_{12}+n_{21})$ |
| `"mcnemar-edwards"` (MTYcc, = Irony's `IT`) | with Yates/Edwards' continuity correction 1; `"mcnemar-cc"`, `"mcnemar-cc-0.25"`, `"mcnemar-cc-0.125"` use 0.5, 0.25, 0.125 |
| `"mcnemar-modified"` (MMT) | Bennett & Underwood: $+1$ in the denominator |
| `"wald"` (WT) | the Wald test with the multinomial variance of $\hat p_{12}-\hat p_{21}$ |
| `"wald-modified"` (MWT) | May & Johnson: $+\tfrac12$ added to $n_{12}$ and $n_{21}$ |
| `"lr"` (LRT) | the likelihood-ratio test on the discordant pairs |
| `"unconditional-exact"` (UET) | Suissa & Shuster's exact test over the nuisance parameter $p_{12}+p_{21}$ (cost $O(n^2)$; $n\lesssim150$) |
| `"unconditional-mcnemar"` (UMT), `"unconditional-lr"` (ULRT), `"revised-mcnemar"` (NMT), `"revised-mcnemar-cc"` | Lu's and Lu et al.'s versions that use *all* pairs, not just the discordant ones |
| `"haber"` (HT) | McNemar with Haber's data-dependent continuity correction |
| `"rr"` (RRT) | Lui's test of the relative risk $p_{1\cdot}/p_{\cdot1}=1$ by weighted least squares |

**Which to use.** Roldán-Nofuentes, Sheth & Vera-Vera (2024) simulate the type I error and power of all of them
($n=20$ to 200): the exact tests (CET, mid-P, UET) never exceed the nominal level; the Wald, likelihood-ratio and relative-risk
tests can be used at any sample size; McNemar (without a correction) and the modified Wald test when the sample is large; the
continuity corrections do not help. May & Johnson and Fagerland et al. recommend mid-P and McNemar, which is why `"mid-p"` is
the default. The tests that use the concordant pairs (UMT, NMT) shrink as the concordant cells grow — they
are meant for tables with few concordant pairs, and give a much larger p-value than McNemar for a table like the one above.

**Not implemented: the `ODT` and `ODMT` tests** (and their continuity-corrected variants). The paper's printed variance formulas
cannot be reconciled with its own worked example: the printed `ODMT` formula gives $\chi^2=1.26$ where the paper reports
4.191 (the printed variance omits a factor $(1-2\hat p^*)^2$ that the delta method requires, and even with it the example comes out at 4.209);
the paper also finds `ODT` badly liberal. They are left out rather than shipped unverified.

## Intervals

```{code-cell} python
print("score :", bk.paired_diff_interval(*tab, 0.05, "score"))
print("Wald  :", bk.paired_diff_interval(*tab, 0.05, "wald"))
print("odds p12/p21, exact conditional:", bk.paired_odds_interval(17, 7))
print("zero discordant pairs, n = 10 — Wald:", bk.paired_diff_interval(0, 0, 0, 10, 0.05, "wald"),
      " score:", tuple(round(v, 3) for v in bk.paired_diff_interval(0, 0, 0, 10, 0.05, "score")))
```

* `paired_diff_interval(..., "score")` is an interval for $p_{12}-p_{21}$ obtained by inverting the **score test**: for a hypothesised
  difference $\delta$ the variance is $(2\tilde p_{21}+\delta-\delta^2)/n$ with $\tilde p_{21}$ the restricted maximum-likelihood estimate
  (a one-dimensional root, since the split of the concordant pairs profiles out in closed form). At $\delta=0$ the score test *is* McNemar's
  test, so the interval excludes 0 exactly when McNemar rejects — a property the tests check on a range of tables. This is the construction of
  Tango (1998); it is derived here and checked by exact coverage (mean 0.952 and minimum 0.937 over 60 random parameter points at $n=30$,
  against 0.932 and 0.885 for Wald), not against Tango's printed values.
* `"wald"` is $\hat d\pm z\sqrt{\widehat{\mathrm{Var}}}$ with the Wald variance of the paper; it degenerates when there are no discordant pairs.
* `paired_odds_interval(n12, n21)` is the exact conditional interval for $p_{12}/p_{21}$: given $n'=n_{12}+n_{21}$, $n_{12}$ is
  $\mathrm{Bin}(n',\theta)$ with $\theta=p_{12}/(p_{12}+p_{21})$, and the Clopper–Pearson interval for $\theta$ maps to $\theta/(1-\theta)$.
  It contains 1 exactly when the conditional exact test does not reject.

## Understand it

**Why pair?** Two models that make *correlated* errors (they both fail the hard questions) differ on few questions, so the same 5-point gap is much
stronger evidence than if the errors were independent — and an independent-samples interval throws that information away.
Conversely a gap built from many discordant questions in both directions is weak evidence. `bk.paired_test` conditions on, or uses,
exactly the right counts.

**Conditional versus unconditional.** The classical tests condition on the number of discordant pairs $n'$, which turns the problem into a binomial one with
$p=\tfrac12$; the McNemar statistic is its normal approximation. Suissa & Shuster (1991) instead treat $p_{12}+p_{21}$ as a nuisance parameter and
maximise the p-value over it, an *exact unconditional* test that is no more conservative than the conditional one. Lu's tests and the "revised" McNemar
tests use the concordant pairs to estimate the variance of the count of successes, which is why they depend on $n_{11}$ and $n_{22}$.

### Verified against the primary source

* **Roldán-Nofuentes, Sheth & Vera-Vera (2024), section 6** (n = 212 diseased and 336 non-diseased patients): the statistics of the McNemar, Wald, modified Wald,
  likelihood-ratio and relative-risk tests reproduce for the sensitivities (4.167, 4.250, 4.077, 4.296, 4.169) and the specificities (0.048, 0.048, 0.045, 0.048, 0.048),
  with their p-values (0.041, 0.039, 0.038, 0.041; 0.827, 0.827, 0.831, 0.827, 0.827). One printed p-value is inconsistent with its own statistic: the modified Wald
  test's 4.077 is printed with p = 0.0403, whereas a chi-square variable on one degree of freedom gives 0.0435.
* **Exact tests** are checked against the binomial distribution (`scipy.stats.binomtest`), the unconditional exact test against a brute-force enumeration, and
  the conditional exact and unconditional exact tests against their guarantee (exact type I error at most 0.05, enumerated over the nuisance parameter).

## References

Roldán-Nofuentes, Sheth & Vera-Vera (2024), *Hypothesis test to compare two paired binomial proportions: assessment of 24 methods*, *Mathematics* 12, 190 ·
Suissa & Shuster (1991), *The 2 × 2 matched-pairs trial: exact unconditional design and analysis*, *Biometrics* 47, 361–372 · May & Johnson (1997), *The validity and power of tests for equality of two correlated proportions*, *Stat. Med.* 16, 1081–1096 · Lu (2010), *A revised version of McNemar's test for paired binary data*, *Commun. Statist. Theory Methods* 39, 3525–3539 · Lui (2001), *Biometrical J.* 43, 313–321 · Haber (1982), *Int. Statist. Rev.* 50, 135–144 · Bennett & Underwood (1970), *Biometrics* 26, 339–343 ·
Fagerland, Lydersen & Laake (2013), *The McNemar test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional*, *BMC Med. Res. Methodol.* 13, 91 ·
Tango (1998), *Equivalence test and confidence interval for the difference in proportions for the paired-sample design*, *Statist. Med.* 17, 891–908 (not in `research/`; this citation is from memory and should be confirmed).
