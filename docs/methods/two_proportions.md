---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Difference of two proportions

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


> **In one line:** you ran two groups (a treatment and a control, version A and version B) and want a
> confidence interval for *how much larger one success rate is than the other* — the
> {term}`risk difference`. Use **Newcombe's hybrid score** by default; use a
> {term}`score interval` (Miettinen–Nurminen) when you want the most defensible interval for a
> regulatory or publication setting.

*New here?* Read {doc}`../foundations/index` first. Every technical word below links to the
{doc}`../glossary`. The rest of the package is about **one** {term}`proportion`; this page is about
**two independent** ones.

This page has two parts: **Use it** (how to call it) and **Understand it** (the maths behind it).

---

## Use it

### Import and call
```python
import binomcikit as bk

# 56 of 70 responded on the new treatment, 48 of 80 on the old one:
bk.diff_interval(56, 70, 48, 80)                       # (lower, upper), Newcombe by default
bk.diff_interval(56, 70, 48, 80, alpha=0.05, method="miettinen-nurminen")

bk.diff_ci(56, 70, 48, 80, method="newcombe")          # a one-row table: estimate, limits, width
bk.list_diff_methods()                                 # the catalogue
```

### Parameters
| name | plain English | formal |
|---|---|---|
| `x1`, `n1` | successes and trials in the first group | counts of the first sample, 0 ≤ x1 ≤ n1 |
| `x2`, `n2` | successes and trials in the second group | counts of the second sample, 0 ≤ x2 ≤ n2 |
| `alpha` | your error budget; `0.05` gives a 95% interval | {term}`alpha` (α), strictly between 0 and 1 |
| `method` | which interval to build | one of the names below |
| `berger_boos` | (exact methods only) restrict the nuisance search to the data-compatible range | {term}`Berger–Boos restriction` γ, e.g. `0.001`; default off |

The interval is for `p1 − p2`. Both limits are clipped into [−1, 1]. Scalars or arrays that
broadcast together are accepted.

### The methods
| `method` | what it is | when to reach for it |
|---|---|---|
| `"newcombe"` (default) | the two {term}`Wilson <score test>` intervals combined (Newcombe's *hybrid score*) | the all-round default: defined for every table, never leaves [−1, 1], near-nominal {term}`coverage` |
| `"newcombe-cc"` | the same from {term}`continuity correction`-widened Wilson intervals | when you must not under-cover (it is conservative) |
| `"miettinen-nurminen"` (`"mn"`, `"score"`) | invert the {term}`score test` for the difference | the recommended "gold-standard" interval; slower (root-finding) |
| `"mee"` | the score interval without the `N/(N−1)` factor | the classical Mee (1984) interval |
| `"agresti-caffo"` | add one success and one failure to each group, then Wald | a very simple, well-behaved closed form |
| `"wald"` | the textbook normal-approximation interval | teaching baseline only |
| `"wald-cc"` | Wald plus the Fleiss {term}`continuity correction` | a conservative Wald |
| `"haldane"` | Haldane's closed form (Newcombe's method 3) | a good closed form that handles zero cells |
| `"jeffreys-perks"` | Haldane's form with Jeffreys–Perks shrunken proportions (method 4) | as above, slightly more conservative at the edges |
| `"hauck-anderson"` | Wald with `n − 1` variances and a `1/(2·min(n1, n2))` correction | needs at least 2 trials per group |
| `"brown-li"` | Wald around the Jeffreys-shrunken proportions `(x + ½)/(n + 1)` | simple and well behaved at the boundaries |
| `"miettinen-nurminen-brown-li"` | two-thirds of the Miettinen–Nurminen limits plus one-third of the Brown–Li limits (Laud & Dane) | a blend that trades their errors against each other |
| `"eo"` | Mohammed's **elliptically optimal** interval: the range of $p_1-p_2$ over the score ellipse; equivalently $\|\hat d-\delta\|\le z\sqrt{V^*(\delta)}$ with the variance *maximised* over the nuisance rather than estimated | you want an interval that never under-covers under the normal approximation, at the price of over-coverage when both proportions are extreme (preprint; verified below) |
| `"fiducial"` | Krishnamoorthy et al.'s closed-form fiducial interval (as given by Cao, Wang & Xie) | comparison only: its infimum coverage is **0** |
| `"mp"`, `"mp-improved"`, `"mp-final"` | Cao, Wang & Xie's **most probable** exact interval $C_0$ and its h-function improvements $C^I$, $C^{IF}$ (small samples; minutes) | the shortest exact intervals known for small samples; see below for what reproduces |
| `"chan-zhang"` | **exact unconditional**: two one-sided exact tests ordered by the Mee score statistic (Chan & Zhang 1999) | you need coverage *guaranteed* ≥ 1 − α for every (p1, p2), small or moderate samples |
| `"agresti-min"` | **exact unconditional**: one two-sided exact test on the same score statistic (Agresti & Min 2001) | the same guarantee with a shorter interval than Chan–Zhang |
| `"santner-snell"` | **exact unconditional**: the {term}`tail method` ordered by the plain difference p̂1 − p̂2 (Santner & Snell 1980) | the oldest exact method and the easiest to explain; the longest of the three |

**Elliptically optimal and the optimal exact intervals.** Mohammed (2026, preprint) keeps both unknown proportions inside the variance of
$\hat p_1-\hat p_2$ — Wilson's idea — which defines an *ellipse* in $(p_1,p_2)$ rather than an interval, and reports the range of $p_1-p_2$ over it (inside the unit
square). The result depends on the data only through $\hat d=\hat p_1-\hat p_2$, is nested in $\alpha$, equivariant ($CI(-\hat d)=-CI(\hat d)$), never degenerate and
never leaves $[-1,1]$; and under the normal approximation its coverage is exactly $2\Phi(zR)-1\ge1-\alpha$, where $R^2=V^*/V$ is the ratio of the least-favourable
to the true variance (so it over-covers when both proportions are extreme: 0.9990 at $p_1=p_2=0.1$, $n=45$). Cao, Wang & Xie (2025) build the shortest known exact intervals
in two steps: the **most probable** (MP) statistic — Sterne's probability ordering extended to a nuisance parameter,
$T_M=\sup_{p_1}\Pr\{f(X';p_1,\delta_0)\le f(x;p_1,\delta_0)\}$ — then Wang's **h-function method**, which repeatedly replaces the interval by the set of $\delta_0$ whose
statistic $\min(\delta_0-L,\,U-\delta_0)$ has p-value above α, converging to $C^{IF}$. These need every table on a grid of $\delta_0$ and $p_1$, so `max_cells` defaults to 400:

```{code-cell} python
import binomcikit as bk

for m in ("eo", "newcombe", "agresti-min", "fiducial"):
    print(f"{m:12s}", tuple(round(v, 4) for v in bk.diff_interval(7, 18, 1, 18, 0.05, m)))
print("mp (5 vs 5 trials, 3 and 1 successes):", tuple(round(v, 3) for v in bk.diff_interval(3, 5, 1, 5, 0.05, "mp")))
```

### What you get back
`diff_interval` returns `(lower, upper)`. `diff_ci` returns a one-row `DataFrame` with `method`,
the four counts, `estimate` (= p̂1 − p̂2), `lower`, `upper` and `width`.

### Examples
```{code-cell} python
import binomcikit as bk

for m in ["wald", "agresti-caffo", "newcombe", "newcombe-cc", "mee", "miettinen-nurminen"]:
    lo, hi = bk.diff_interval(56, 70, 48, 80, 0.05, m)
    print(f"{m:20s} [{lo:+.4f}, {hi:+.4f}]")
```

An empty cell is not a problem for the hybrid and score methods, but it is for Wald:

```{code-cell} python
# 0 of 10 versus 0 of 10: Wald collapses to a single point, Newcombe does not
print(bk.diff_interval(0, 10, 0, 10, 0.05, "wald"))
print(bk.diff_interval(0, 10, 0, 10, 0.05, "newcombe"))
```

### Gotchas
- This is the **difference** `p1 − p2`. Ratios and odds ratios are not covered here.
- The groups must be **independent** (not the same subjects measured twice — that is a paired
  design, which needs a different interval).
- **Wald** returns a zero-width interval when both groups have 0 (or all) successes, and its
  {term}`coverage` is the least reliable of the set.
- **Naming differs between packages.** Here (and in `statsmodels`) `"score"` means the Miettinen–Nurminen interval; in
  the `DBCI` package `"score"` is an alias of Newcombe's hybrid score.
- Swapping the groups negates the interval: `diff_interval(x2, n2, x1, n1)` returns
  `(−upper, −lower)`.
- The three **exact unconditional** methods enumerate every possible table, so their cost grows with
  `(n1 + 1)(n2 + 1)`: about a second for 35 + 35 observations, much longer beyond ~150 + 150. They refuse tables above
  `max_cells` (default 30 000) and point you to the score methods instead. They return the hull of the values an exact
  test accepts, found on a 101-point scan and then by bisection, so a confidence set made of two separate pieces
  narrower than the scan step could be missed (Agresti & Min note this is theoretically possible but rare).

---

## Understand it

### The idea, before any symbols
Each group has its own wobble (see the {doc}`Wald <wald>` page). The difference of two wobbly
numbers wobbles more than either one alone. The cheap answer adds the two wobbles together and
stretches a symmetric interval around the difference — the **Wald** interval. It inherits Wald's
problems for each group. The better answers keep the idea but borrow a good single-group
interval (Wilson) or a good *test* (the {term}`score test`).

### Newcombe's hybrid score
Take the Wilson interval `(l1, u1)` for the first group and `(l2, u2)` for the second. With
`d = p̂1 − p̂2`:

$$L = d - \sqrt{(\hat p_1 - l_1)^2 + (u_2 - \hat p_2)^2}, \qquad
U = d + \sqrt{(u_1 - \hat p_1)^2 + (\hat p_2 - l_2)^2}.$$

The lower limit uses the *lower* distance of the first group and the *upper* distance of the
second, because the difference is smallest when `p1` is as small and `p2` as large as their
intervals allow. Combining distances in quadrature (not by adding) is what keeps the result
honest. The `-cc` version swaps in {term}`continuity correction` Wilson limits.

### Score intervals: Miettinen–Nurminen and Mee
For a hypothesised difference `δ`, find the {term}`restricted maximum likelihood estimate`
`(p̃1, p̃2)` — the most likely pair of rates *subject to* `p1 − p2 = δ` — and form

$$Z^2(\delta) = \frac{(\hat p_1 - \hat p_2 - \delta)^2}{\lambda\left(\tilde p_1\tilde q_1 / n_1 + \tilde p_2\tilde q_2 / n_2\right)}, \qquad q = 1 - p,$$

with `λ = 1` (Mee) or `λ = N/(N−1)`, `N = n1 + n2` (Miettinen–Nurminen). The interval is every
`δ` with `Z²(δ) ≤ z²`. There is no closed form, so the limits are found by root-finding on each
side of the estimate; the restricted estimate itself is found by solving a one-dimensional
equation (the log-likelihood is concave in `p̃1`, so the solution is unique).

:::{dropdown} How the code finds the limits
`_restricted_mle` solves the derivative of the restricted log-likelihood in `p̃1` on the allowed
range `[max(0, δ), min(1, 1 + δ)]` (it returns an endpoint when the derivative never changes sign,
which is what happens for zero cells). `_score_limits` then brackets the crossing
`Z²(δ) = z²` between the estimate `d` and the edge `±1` and calls Brent's method to full double
precision. If `Z²` never reaches `z²` before the edge, the limit is the edge itself.
:::

### Exact unconditional intervals
The intervals above are *approximate*: their coverage can dip below 95% for some (p1, p2). An
{term}`exact unconditional interval` removes that risk. For a hypothesised difference δ the data's distribution still
depends on the unknown {term}`nuisance parameter` (say p1, with p2 = p1 − δ). The exact p-value of a table is
therefore the **largest** tail probability over every admissible p1:

$$p(\delta) = \sup_{p_1 \in I(\delta)} \; \sum_{x \,:\, T(x) \ge T(x_{\text{obs}})} \binom{n_1}{x_1} p_1^{x_1} (1-p_1)^{n_1-x_1}\binom{n_2}{x_2} (p_1-\delta)^{x_2} (1-p_1+\delta)^{n_2-x_2},$$

with $I(\delta) = [\max(0, \delta), \min(1, 1+\delta)]$. The interval is every δ the test does not reject. The three methods
differ only in the ordering statistic $T$ and in how the tails are used:

* **Chan–Zhang** keeps δ only if *both* one-sided p-values (upper tail $T \ge T_{obs}$ and lower tail $T \le T_{obs}$)
  exceed α/2 (the {term}`tail method`), with $T$ the {term}`score test` statistic computed from the
  {term}`restricted maximum likelihood estimate`.
* **Agresti–Min** uses one two-sided p-value over $|T| \ge |T_{obs}|$ and keeps δ if it exceeds α. It is usually shorter.
* **Santner–Snell** is the tail method with the unstandardised $T = \hat p_1 - \hat p_2$, which ties many tables
  and is therefore the most conservative.

**The Berger–Boos restriction** (`berger_boos=γ`). Taking the worst case over the *whole* range of the nuisance parameter can be
over-cautious when the worst case sits far from anything the data support. Berger & Boos (1994) maximise instead over a
$100(1-\gamma)\%$ confidence set for it; Chan & Zhang (1999, §4) do this with two Clopper–Pearson intervals $(L_1,U_1)$ for $p_1$ and
$(L_2,U_2)$ for $p_2$, so that for a hypothesised difference δ the nuisance $p_1$ ranges over
$\max(L_1,L_2+\delta)\le p_1\le\min(U_1,U_2+\delta)$. The price is a penalty: each one-sided test is run at $\alpha/2-\gamma$ (the two-sided
Agresti–Min test at $\alpha-2\gamma$), and since $\Pr(p_1\notin A_1\text{ or }p_2\notin A_2)\le2\gamma$ the total error stays at most α. The restricted
search shortens the interval when the unrestricted worst case is extreme (0 of 10 against 0 of 10, simple statistic: ±0.456 → ±0.424) and
costs a little width otherwise (9/10 vs 5/10: (−0.020, 0.741) → (−0.024, 0.743)). Fagerland et al. (2011) note that Chan & Zhang and Agresti & Min
find it does not improve their own intervals, that Santner–Snell is the most sensitive to γ, and that StatXact's default is $10^{-6}$.

```{code-cell} python
for g in (0.0, 0.001):
    print(f"gamma={g:<6}", {m: tuple(round(v, 3) for v in bk.diff_interval(0, 10, 0, 20, 0.05, m, berger_boos=g))
                            for m in ("santner-snell", "chan-zhang")})
```

Because the p-value is a worst case, coverage is at least 1 − α everywhere (`tests/test_twoprop_exact.py` checks this
directly by summing binomial probabilities).

```{code-cell} python
import binomcikit as bk

# the 7/34 versus 1/34 example from Fagerland et al. (2011), Table 3
for m in ["wald", "newcombe", "miettinen-nurminen", "chan-zhang", "agresti-min", "santner-snell"]:
    lo, hi = bk.diff_interval(7, 34, 1, 34, 0.05, m)
    print(f"{m:20s} [{lo:+.3f}, {hi:+.3f}]")
```

### How well do they work? Exact coverage
For two groups of 15, the exact {term}`coverage` (every possible table, weighted by its binomial
probability, at 95% nominal) at five representative `(p1, p2)` pairs:

```{code-cell} python
import numpy as np
from scipy import stats
import binomcikit as bk

def exact_coverage(method, n1, n2, p1, p2, alpha=0.05):
    w1 = stats.binom.pmf(np.arange(n1 + 1), n1, p1)
    w2 = stats.binom.pmf(np.arange(n2 + 1), n2, p2)
    delta, cov = p1 - p2, 0.0
    for x1 in range(n1 + 1):
        for x2 in range(n2 + 1):
            lo, hi = bk.diff_interval(x1, n1, x2, n2, alpha, method)
            cov += w1[x1] * w2[x2] * (lo - 1e-12 <= delta <= hi + 1e-12)
    return cov

grid = [(0.3, 0.2), (0.5, 0.5), (0.7, 0.4), (0.15, 0.1), (0.9, 0.8)]
rows = {m: [exact_coverage(m, 15, 15, a, b) for a, b in grid]
        for m in ["wald", "agresti-caffo", "newcombe", "newcombe-cc", "mee", "miettinen-nurminen"]}
import pandas as pd
pd.DataFrame(rows, index=[f"p1={a}, p2={b}" for a, b in grid]).round(3)
```

Reading the table: Wald dips below 0.95 at several pairs; the hybrid and score intervals sit
close to 0.95; the `-cc` version sits above it (conservative by design). This page has a
coverage **table** rather than a figure; for a figure of one method's whole coverage curve use
the single-proportion tools in {doc}`../evaluating_intervals`.

### Verified against
* **Published tables:** 88 intervals from Newcombe (1998), Table II (as recast in the SAS paper *Constructing Confidence Intervals for the
  Differences of Binomial Proportions in SAS*) and SAS output, for twelve methods (all of those above) on nine tables including the boundary ones (0/10 vs 0/20, 10/10 vs 0/10), all within the four printed
  decimals (`tests/test_twoprop.py::test_matches_published_tables`).
* **Software manuals:** the SAS paper and the PASS manual print the same definitions (Mee: `λ = 1`; Miettinen–Nurminen: `λ = N/(N−1)`
  and the closed-form constrained estimate; Newcombe's methods 10 and 11).
* **Other implementations:** `"wald"`, `"agresti-caffo"` and `"newcombe"` agree with `statsmodels.stats.proportion.
  confint_proportions_2indep` to 1e-12, and `"wald-cc"` / `"newcombe-cc"` agree with the `DBCI` package to 1e-9. The two score methods
  solve the defining equation `Z²(δ) = z²` to ~1e-15 at every interior limit (checked directly in the tests, because `DBCI`'s score
  limits are only accurate to ~1e-5 and the released `statsmodels` `score` option used the wrong constrained estimate, fixed on its
  `main`; see `planning/COMPETITOR_REPOS.md`).
* **Read first-hand (2026-10-04), `tests/test_primary_sources.py` and `tests/test_twoprop_exact.py`:**
  * *Miettinen & Nurminen (1985):* the variance carries the factor $S/(S-1)$ (their eq. 8), and Examples 3 and 4 print the limits −0.17 to 0.28
    (0/10 vs 0/20) and −0.28 to 0.17 (10/10 vs 20/20); both reproduce.
  * *Hauck & Anderson (1986), Agresti & Caffo (2000), Brown & Li (2005):* the definitions in the table above are the papers'
    (Brown & Li's eq. 6 is the Jeffreys-estimate interval; their separate "recentered" interval, eq. 8, is not implemented because
    its truncation rule is stated only for the hypothesised δ, so a closed form would need guessing).
  * *Fagerland et al. (2011), Table 3 (7/34 vs 1/34):* Wald, Agresti–Caffo, Newcombe and the exact Chan–Zhang and Agresti–Min rows
    reproduce at the printed precision. The printed "Miettinen–Nurminen" row (0.028, 0.34) is what the **Mee** interval gives
    (0.0284, 0.3439); `"miettinen-nurminen"` gives (0.0270, 0.3453), and an independent brute-force evaluation of the corrected score
    statistic is ±1.96 at exactly those limits, so the library follows the paper's own definition (its eq. 9 carries the correction)
    and the printed row looks like an uncorrected value. The released `statsmodels` `score` option gives a third answer, (0.0273, 0.3434).
  * *Chan & Zhang (1999), Table 1* (seven examples, entire nuisance domain): both the simple-difference column (the Santner–Snell
    construction) and the score column reproduce, to the printed three decimals (one limit, 0.308 against 0.309, differs by 1e-3).
  * *Agresti & Min (2001), Table 3* (n1 = n2 = 10, 11 outcomes): all 44 Chan–Zhang and Agresti–Min limits reproduce. Their
    **Santner–Snell column does not** (it is 0.003–0.004 wider than the tail method gives, for example ±0.459 against our ±0.456 at
    5/10 vs 5/10), while the same construction matches Santner & Snell's own Table 3 (n1 = n2 = 2, nine intervals) and the simple-difference
    column of Chan & Zhang's Table 1. Fagerland's Santner–Snell cell for 7/34 vs 1/34 (−0.069, 0.41) likewise differs from ours
    (−0.0755, 0.4125) in the lower limit. We could not tell which numerical convention those two used, so `"santner-snell"` follows
    the original paper's definition and the two papers that match it.
  * *Chan & Zhang (1999), Table 1, restricted search (γ = 0.001):* the same seven examples with the Berger–Boos restriction, for both the simple-difference
    (Santner–Snell) and the score (Chan–Zhang) construction, 28 limits in all with the unrestricted columns, to the printed three decimals; coverage ≥ 1 − α
    with the restriction is also checked by summing binomial probabilities over a grid of (p1, p2).
  * *Mohammed (2026), arXiv:2609.10865 (a preprint by an independent researcher, not peer reviewed):* the EO intervals in the Fig. 9 caption
    (n = 20: [−0.0594, 0.5155] and [0.4778, 0.8908]), the corner value 0.8248 at $\hat d=1$, **all 27 exact coverages of Table 2** (EO, Wald and Newcombe at nine parameter pairs,
    n = 45, to four decimals, and the variance-inflation factors R and the normal-approximation coverage), and **all of Table 3** (mean, minimum, maximum, RMSE of the exact coverage
    over a grid, for n = 20 and 45). Verifying EO by exact enumeration, as the paper's claims invite, confirms them; it also confirms that the existing Wald and Newcombe
    implementations reproduce their columns.
  * *Cao, Wang & Xie (2025), Tables 4–6:* the hybrid-score and fiducial intervals reproduce (total length 30.9645 and 29.6311, infimum coverage ≈ 0.832 and 0, and the limits at
    (7, 18, 1, 18) and (21, 23, 15, 18)); the Agresti–Min interval and its h-function improvements reproduce at every step (total lengths 34.809 → 34.674 → 34.555 against
    34.8143 → 34.6751 → 34.5514), as does the converged improvement of the hybrid score (34.5957 against 34.5952). The MP interval $C_0$ reproduces to 0.1% (total length 34.955 against 34.9502
    at n = 5; 188.73 against 188.96 at n = 18; limits [0.0543, 0.5604] against [0.0540, 0.5605] at (7, 18, 1, 18)), is exact (infimum coverage 0.9500) and symmetric. **Not reproduced:**
    our one-step and final improvement of the MP interval is 0.9% longer than Table 4 at n = 5 (34.74 against 34.4392) and so does not beat the improved Agresti–Min interval there as the paper
    reports, although at n = 18 it is within 0.02% (187.79 against 187.75); the paper's one-step improvement of the (approximate) hybrid-score interval (39.386) and its improved fiducial interval
    (35.4354) are likewise not reproduced. The discretisation (grid on δ₀ and p₁) is not the cause (the results are stable under refinement), so treat the `"mp-improved"` and `"mp-final"` limits
    as *exact and shorter than Agresti–Min's in most cases tested, but not guaranteed to match the paper's tables*.
* **Not yet:** Newcombe (1998) on the *difference* (Stat. Med. 17, 873–890; Newcombe's single-proportion paper in the same issue
  has been read) and Mee (1984, Biometrics 40) are not in `research/`; the Mee citation here is from memory and should be confirmed.

### References
Newcombe (1998), *Statistics in Medicine* 17, 873–890 · Miettinen & Nurminen (1985), *Statistics
in Medicine* 4, 213–226 · Mee (1984), *Biometrics* 40, 1175–1176 · Agresti & Caffo (2000),
*The American Statistician* 54, 280–288 · Fagerland, Lydersen & Laake (2011), *Statistical Methods
in Medical Research* 24 · Chan & Zhang (1999), *Biometrics* 55, 1202–1209 · Agresti & Min (2001), *Biometrics* 57, 963–971 ·
Santner & Snell (1980), *JASA* 75, 386–394 · Hauck & Anderson (1986), *The American Statistician* 40, 318–322 ·
Brown & Li (2005), *J. Statist. Plann. Inference* 130, 359–375 · Cao, Wang & Xie (2025), *An optimal exact confidence interval for the difference of two independent binomial proportions*,
*Stat. Methods Med. Res.* 34, 98–110 · Wang (2010), *Ann. Statist.* 38, 1227–1243 (the h-function method, as cited by Cao et al.) · Mohammed (2026), *The elliptically optimal confidence interval: a bivariate extension of Wilson's score method*, arXiv:2609.10865 (preprint).
