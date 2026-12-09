---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Extended approximate intervals

Closed-form and near-closed-form intervals — fast (a whole table in one array expression) but, unlike
the {doc}`exact family <extended_exact>`, not *guaranteed* at every θ. All take the usual call:

```python
bk.ci(x=3, n=20, method="lr-star")        # one interval
bk.ci(n=20, method="lr-star")             # every x = 0..20
bk.limits(20, 0.05, "lr-star")            # just the two arrays — the fast path
```

## Use it — what is here

| `method=` | What it is | Reach for it when | Watch out for |
|---|---|---|---|
| `"lr-star"` | Barndorff-Nielsen's higher-order likelihood r\* — normal to *third* order | you want near-exact coverage with no discreteness repair | boundary rows use the exact one-sided closed forms |
| `"cressie-read"` (`lam=`) | the {term}`power divergence` family; `lam=1` *is* Wilson, `lam=0` *is* the LR interval | you want a one-parameter dial between Wilson and LR | `lam > -1` |
| `"score-cc"` | Wilson with continuity correction (Newcombe 4; PASS's "score-cc") | you need a *strictly conservative* approximation | the original `cicsc` port leaves x = 0, n uncorrected — this one does not |
| `"arcsine-anscombe"` | arcsine with continuity **and** Anscombe's correction (Pires & Amado XVII) | strictly conservative, essentially Clopper–Pearson's length | `clamp=False` follows the printed formula literally |
| `"arcsine-shifted"` | arcsine with an Anscombe 3/8-shifted centre, `(x + 3/8)/(n + 3/4)`, and width `z/(2√n)` | the arcsine used by DescTools and DBCI | not clamped at x = 0 / n, like the plain arcsine. Anscombe (1948, §3) himself gives the variance of the shifted angle as ≈ `1/(4(n + ½))`, so this is *not* his interval: it keeps DescTools' width |
| `"modified-wilson"`, `"modified-jeffreys"` | Brown–Cai–DasGupta's boundary repairs | Wilson/Jeffreys behave oddly at x = 1, 2, n−1, n−2 | follows R `DescTools` exactly |
| `"pratt"` | Pratt's closed-form approximation to Clopper–Pearson (the inversion of the Paulson–Camp cube-root approximation, Pratt 1968 II, eq. 10.6) | a CP-like interval with no beta quantiles | tracks exact CP to ≤ 1e-3 |
| `"mean-pratt"` | Vollset's average of Pratt's limits for neighbouring outcomes, a closed-form stand-in for the mid-P interval | a mid-P-like interval with no root-finding | boundary rows follow Pratt (see the docstring); reproduces Vollset's Table I |
| `"andersson-nerman"` | Andersson (2024): test inversion of the Wald pivot corrected for its covariance with the variance estimator; centre shifted by `z²(1−2p̂)/(2n)` | you want coverage that is *provably* never below Wilson's (Thm 3.1) and can pay for it in length | longer than Wilson (expected length 0.3063 vs 0.2926 at n = 40, p = 0.5); equals Wald at p̂ = ½; leaves [0, 1] (and is clamped) when n ≤ z² |
| `"guan"` (`a=0.3`) | Guan (2012): Wilson with the `1/4` in the variance term replaced by `a`; `a = 1/4` *is* Wilson | you want Wilson's simplicity without its coverage spike near 0 and 1 (his recommendation at 90, 95, 99 %) | slightly longer than Wilson; coverage *increases* with `a` (Thm 1); limits can leave [0, 1] for large `a` |
| `"wald-bs"` | Blyth–Still Wald (Vollset's `WBS`; Guan eq. 3): Wald with an inflated quantile plus `1/(2n)` | reproducing published comparisons (Vollset 1993) | undefined for n ≤ 5 at 95 % (returns [0, 1]); collapses to `[0, 1/(2n)]` at x = 0 |
| `"wilson-tuned"`, `"agresti-coull-tuned"`, `"logit-tuned"`, `"clopper-pearson-tuned"` (`tune="acd"` or `"l2"`) | the classical interval with its quantile *tuned* so the exact {term}`coverage` curve fits the nominal level (Konietschke & Brunner 2026; Reiczigel 2003) | small samples, when you want the classical form but average coverage that is exactly nominal; tuned Clopper–Pearson behaves like mid-P | tuning trades minimum coverage for calibration; `tune="l2"` is numerical (≈3 decimals); see `bk.tune_gamma` |
| `"soc"` | Cai's second-order-corrected score | the most symmetric one-sided coverage among approximations | ported from `binGroup` |
| `"cloglog"`, `"probit"` | Wald on the complementary-log-log / probit scale | rare events (cloglog) | asymmetric (cloglog) |
| `"freeman-tukey"` | double-arcsine, the meta-analysis standard | pooling proportions near 0 or 1 | under-covers at x = 0 |
| `"poisson"` | Garwood's Poisson interval | **rare events**, large n | conservative upper limit |
| `"wald-i"`, `"wald-i-cc"`, `"wald-recentred"`, `"wald-recentred-cc"` | Wald with exact boundary rows; recentred at the Wilson centre | teaching / comparing the Wald repairs | min coverage ≈ 0.83 — *not* conservative |
| `"analytic-percentile"`, `"analytic-bcp"` (+ `-cc`) | the percentile / bias-corrected bootstrap computed **exactly** | you want a bootstrap without Monte Carlo | |
| `"unif-wilson"`, `"split-wilson"` | Wilson on noise-smoothed data (Thulin 2014; Decrouez & Hall 2014) | damping the coverage saw-tooth | randomised (seeded) |

```{code-cell} python
import binomcikit as bk

bk.compare(
    x=3, n=20,
    methods=["wilson", "lr-star", "cressie-read", "score-cc", "arcsine-anscombe",
             "pratt", "soc", "modified-wilson", "exact"],
)
```

## Understand it

**Cressie–Read is a continuum.** The {term}`power divergence` statistic
$2/(\lambda(\lambda+1))\sum O[(O/E)^\lambda - 1]$ over the two cells (successes, failures) gives Pearson's
$\chi^2$ at $\lambda=1$ and the {term}`likelihood-ratio statistic` at $\lambda\to0$. The interval is the set
of θ where the statistic is at most $z^2$ — so these are *identities*, not approximations, and the test-suite
asserts them to machine precision:

```{code-cell} python
import numpy as np

n, a = 20, 0.05
cr1 = bk.ci(n=n, alpha=a, method="cressie-read", lam=1.0)
cr0 = bk.ci(n=n, alpha=a, method="cressie-read", lam=0.0)
print("lam=1 vs Wilson : max |diff| =", float(np.abs(cr1.LCRD - bk.cisc(n, a).LSC).max()))
print("lam=0 vs the LR interval: max |diff| =", float(np.abs(cr0.LCRD - bk.cilr(n, a).LLR).max()))
```

**r\* is the accurate one.** The ordinary signed likelihood-ratio root $r$ is standard normal only to first
order. Barndorff-Nielsen's $r^*=r+r^{-1}\log(q/r)$ — with $q$ the Wald statistic on the logit scale — is
normal to *third* order, which is why its coverage tracks the nominal level so closely *without* any
{term}`discreteness` correction:

```{code-cell} python
rec = bk.recommend(n=40, methods=["wald", "wilson", "lr", "lr-star", "cressie-read", "exact"])
rec[["method", "mean_coverage", "min_coverage", "mean_length"]].round(4)
```

**Tuned intervals: fit the coverage curve, not the formula.** A classical interval is a formula plus a
quantile $\gamma$ (1.96 at 95%; for Clopper–Pearson the one-sided tail probability). Because the exact
{term}`coverage` curve $C_n(p;\gamma)$ is computable for every $\gamma$, $\gamma$ itself can be chosen to
minimise a risk of that curve — `tune="acd"` makes the *average* coverage $\int_0^1 C_n(p)\,dp$ exactly $1-\alpha$
(an exact root, since the average coverage is continuous and increasing in $\gamma$), and `tune="l2"` minimises
$\int_0^1 (C_n(p)-(1-\alpha))^2\,dp$. The interval keeps its familiar form; only the width changes:

```{code-cell} python
for fam in ["wilson", "agresti-coull", "logit", "clopper-pearson"]:
    print(f"{fam:16s} gamma*(acd) = {bk.tune_gamma(10, 0.05, fam, 'acd'):.4f}   gamma*(l2) = {bk.tune_gamma(10, 0.05, fam, 'l2'):.4f}")

bk.compare(x=3, n=10, methods=["clopper-pearson-tuned", "exact", "midp", "wilson-tuned", "wilson"])
```

For large $n$ the tuned $\gamma^*$ returns to the classical quantile (the tuning is a *small-sample*
correction); and tuned Clopper–Pearson lands close to the mid-P interval, as Reiczigel (2003) showed. A Wald
interval cannot be tuned usefully, because it collapses to a point at $x=0$ and $x=n$.

**Pires & Amado's classification.** Of twenty methods, only Clopper–Pearson, **Score-cc** and
**arcsine-cc-Anscombe** keep their minimum coverage at or above $1-\alpha-0.005$ for every $n\ge10$ (their
"strictly conservative" group); Add-4 is the best of those that are only *correct on average*. Both claims are
reproduced here by exact enumeration:

```{code-cell} python
import scipy.stats as st

def min_mean_cov(method, n, a=0.05):
    lo, hi = bk.limits(n, a, method)
    th = np.linspace(1e-4, 1 - 1e-4, 4000)
    pm = st.binom.pmf(np.arange(n + 1)[None, :], n, th[:, None])
    cov = (pm * ((lo[None, :] < th[:, None]) & (th[:, None] < hi[None, :]))).sum(axis=1)
    return round(float(cov.min()), 4), round(float(cov.mean()), 4)

for m in ["exact", "score-cc", "arcsine-anscombe", "wilson", "wald-i"]:
    print(f"{m:18s} n=40  (min, mean) coverage =", min_mean_cov(m, 40))
```

:::{admonition} A defect we found upstream
:class: warning
`DescTools::BinomCI(method="pratt")` — and the Python package `DBCI`, which copies it — compute the **lower**
limit from an expression that drifts from exact Clopper–Pearson by up to **0.13** (n = 20, x near n).
binomcikit uses the mirror construction $L(x)=1-U(n-x)$, accurate to ≤ 1e-3. `DBCI`'s modified-Wilson upper limit
near x = n is also wrong (at n = 60, x = 59 it returns an upper limit *below* its lower limit). Both are
pinned by tests so the discrepancy cannot silently return.

Now confirmed against the papers themselves (2026-10-04): Vollset (1993) defines the lower Pratt limit as
"$P_l(x) = 1 - P_u(n - x)$", which is our construction and not DescTools'; and Brown, Cai & DasGupta (2001, §4.1.1)
prescribe a "symmetric prescription" for the upper limit of the modified Wilson interval, i.e. the mirror image of the
lower one, which is the `1 -` that `DBCI` leaves out.
:::

### Verified against the primary sources
* **Vollset (1993), Table I** (n = 10, 100, 1000 at x = 5, 95%): Wald, Wald-cc, logit-Wald (with and without the ½
  addition), Wilson, score-cc, likelihood ratio, mid-P, Pratt, mean Pratt and Clopper–Pearson reproduce all six printed
  limits to the four printed decimals. One printed arcsine cell (0.2097) is a misprint: that interval must be symmetric
  about 0.5, and the formula gives 0.2096. The Blyth–Still Wald column (`WBS`, now `"wald-bs"`) reproduces as well.
* **Brown, Cai & DasGupta (2001), Table 4:** the modified Wilson boundary limits $\lambda_x/n$ for 1 − α = 0.90, 0.95, 0.99
  and x = 1, 2, 3, plus the mirror-image upper limits.
* **Newcombe (1998), Table I** (single proportion: 81/263, 15/148, 0/20, 1/29 by his seven methods) reproduces to the printed four decimals.
* **Andersson (2024)**: the expected length 0.3063 at n = 40, p = ½ (Wilson 0.2926) and the boundary rows; coverage at least Wilson's, as his Theorem 3.1 proves, checked by exact enumeration.
* **Guan (2012)**: his Theorem 1 coverage identity (eq. 10) holds exactly for every `a`; `a = 1/4` is Wilson.
* **Konietschke & Brunner (2026), Tables 1 and 2** (n = 10, 95%): every bound of the average-coverage-tuned intervals for all four families, and the printed $\gamma^*$. The $L_2$ optimum agrees to about 0.003–0.006 in $\gamma$ and our $\gamma^*$ has the *lower* risk for three of the four families, because the risk is a step function of $\gamma$ and the minimiser is only defined to about three decimals (the paper's Remark 1).
* **Blaker (2000), Table 1**, **Sterne (1954)**, **Casella (1986)**: see {doc}`extended_exact`.

All of these are pinned in `tests/test_primary_sources.py`.

## References

Barndorff-Nielsen (1986), *Biometrika* 73 · Brazzale, Davison & Reid (2007), *Applied Asymptotics* · Cressie &
Read (1984), *JRSS-B* 46 · Newcombe (1998), *Stat. Med.* 17 · Pires & Amado (2008), *REVSTAT* 6 · Cai (2005),
*JSPI* 131 · Brown, Cai & DasGupta (2001), *Statist. Sci.* 16 · Pratt (1968), *JASA* 63 · Garwood (1936),
*Biometrika* 28 · Thulin (2014), arXiv:1402.6536 · Decrouez & Hall (2014) · Vollset (1993), *Stat. Med.* 12, 809–824 ·
Anscombe (1948), *Biometrika* 35, 246–254 · Newcombe (1998), *Stat. Med.* 17, 857–872 · Andersson (2024), *Stat* 13, e70027 ·
Guan (2012), *JSPI* 142, 785–793 · Konietschke & Brunner (2026), *Statistical Papers* 67:115 · Reiczigel (2003), *Stat. Med.* 22, 611–621.
