---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Extended exact, optimal and guaranteed intervals

Intervals whose coverage is guaranteed by *construction*, plus the criterion (`locally_correct`) for judging
the rest. All of them see the data only through `(x, n)`, so they feed the full {doc}`evaluation suite
<../evaluating_intervals>`.

| `method=` | Guarantee | In one line | Cost |
|---|---|---|---|
| `"sterne"` | {term}`exact interval` | accept the *most probable* outcomes first (Sterne's probability ordering) — shorter than Clopper–Pearson, not equal-tailed | per-row root |
| `"bsc"` | {term}`exact interval` | Blyth–Still–Casella: Clopper–Pearson shrunk until coverage touches 1 − α — the interval StatXact reports | global, ~O(n²) |
| `"admissible"` (`"refined-cp"`, `"wang"`) | {term}`exact interval`, {term}`admissible interval` | Wang's refined Clopper–Pearson: squeeze CP one outcome at a time until it cannot be shortened without losing 1 − α — unique, a subset of CP at every x | global, ~O(n²), n ≤ 1 500 |
| `"lco"` (`"schilling-doi"`) | {term}`exact interval`, length/coverage optimal | Sterne's shortest intervals with the gaps repaired: minimal average length *and* the highest coverage among all such procedures (`adjust="mean"` gives the paper's shorter, approximate variant) | global, n ≤ 300 |
| `"olc"` | {term}`locally correct` | the shortest equal-tailed interval whose coverage averages to 1 − α/2 between spikes (Garthwaite et al. 2024) | per-row root, n ≤ 50 000 |
| `"coverage-adjusted"` | min coverage ≥ 1 − α′ | Clopper–Pearson at an *adjusted* level α′ so the **mean** coverage is 1 − α (Thulin 2014) | scalar root |
| `"witting"` (`"stevens"`) | {term}`randomised interval` — **exactly** 1 − α | the only interval that is not {term}`conservative` anywhere; costs a coin flip | vectorised root |
| `"hoeffding"`, `"chernoff"`, `"bernstein"`, `"empirical-bernstein"` | {term}`concentration inequality` | no asymptotics, valid at every n — wide, but unconditional | closed form / root |

## Use it

```{code-cell} python
import binomcikit as bk

bk.compare(3, 20, methods=["exact", "blaker", "sterne", "bsc", "olc", "wilson", "coverage-adjusted"])
```

Notice the ordering: the guaranteed intervals (`sterne`, `bsc`) are visibly shorter than Clopper–Pearson, and
the {term}`locally correct` OLC interval shorter still — at the price of not guaranteeing coverage at every θ.

### Audit any interval with `locally_correct`

```{code-cell} python
for m in ["exact", "midp", "olc", "wilson", "jeffreys"]:
    r = bk.locally_correct(20, 0.05, m)
    print(f"{m:9s} locally correct: {str(r['locally_correct']):5s}  worst cycle average {r['min_average']:.4f}  (target {r['target']}) ")
```

That reproduces Garthwaite, Moustafa & Elfadaly's published finding: Clopper–Pearson and Mid-P pass, **Wilson
does not**. The `cycles` table inside the result shows *where* an interval falls short:

```{code-cell} python
cyc = bk.locally_correct(20, 0.05, "wilson")["cycles"]
cyc[cyc.average < 0.975 - 1e-9].round(4).head()
```

### Randomised: exactly 1 − α

```{code-cell} python
import numpy as np, scipy.stats as st

def witting_coverage(n, a, theta, draws=121):
    k = np.arange(n + 1)
    pm = st.binom.pmf(k, n, theta)
    tot = 0.0
    for u in (np.arange(draws) + 0.5) / draws:
        w = bk.ciwitting(n, a, u=u)
        tot += pm[(w.LWIT.to_numpy() < theta) & (theta < w.UWIT.to_numpy())].sum()
    return tot / draws

for th in (0.1, 0.5, 0.9):
    print(f"theta={th}: Witting/Stevens coverage = {witting_coverage(10, 0.05, th):.3f}   (nominal 0.950)")
```

## Understand it

**Sterne / Blyth–Still–Casella.** For each hypothesised θ an *acceptance region* is a set of outcomes with
total probability ≥ 1 − α. Clopper–Pearson builds it from the two tails; **Sterne** instead collects the most
probable outcomes first, which is the *smallest* such set. The interval is every θ whose acceptance region contains the
observed x. Because the regions have minimal size, the intervals are shortest on average (`sterne` and `bsc` have
the same total length at n = 20 — see the cell below — and both are about 6% shorter than Clopper–Pearson); the
construction is computed exactly (Dümbgen 2021), with no grid.

```{code-cell} python
s = bk.ci(n=20, alpha=0.05, method="sterne"); cp = bk.ci(n=20, alpha=0.05, method="exact")
print("Dümbgen's published example n=20, x=5: (0.104, 0.475)  ->  ours", tuple(s.iloc[5][["LSTE", "USTE"]].astype(float).round(3)))
print("total length  Sterne", round(float((s.USTE - s.LSTE).sum()), 4), " Clopper–Pearson", round(float((cp.UEX - cp.LEX).sum()), 4))
```

**Admissible (Wang's refined Clopper–Pearson).** Among exact intervals with symmetric ($U(x)=1-L(n-x)$) and monotone limits, one
is *admissible* if no other is contained in it at every $x$ — it cannot be shortened anywhere without breaking the
guarantee. Wang (2014) constructs such an interval by *squeezing one outcome at a time*: starting from Clopper–Pearson, take
$x=\lfloor n/2\rfloor,\dots,1,0$ in turn and, with its mirror $n-x$, raise the lower limit and lower the upper limit as far
as the **infimum coverage** stays at least $1-\alpha$. The result is unique, so no subjective choice remains, and it is a
sub-interval of Clopper–Pearson at every $x$. The infimum coverage is attained at the left limits $L(j)^-$ (Wang 2007), so it
is evaluated exactly at those points rather than on a grid, and (Wang, Yu & Zhang 2025) only at the few points where the
coverage function changed in the current step, which makes each limit a bisection:

```{code-cell} python
import pandas as pd

lo, hi = bk.limits(8, 0.05, "admissible")
cp_lo, cp_hi = bk.limits(8, 0.05, "exact")
pd.DataFrame({"L admissible": lo, "U admissible": hi, "L Clopper–Pearson": cp_lo, "U Clopper–Pearson": cp_hi}).round(4)
```

That is Table 1 of Wang (2014) for n = 8 (his column $C^I$). It is the interval Wang recommends for practice. It is
shorter than Clopper–Pearson at *every* x, yet its infimum coverage is exactly 0.95; the price is computation (about a second at
n = 100, 45 s at n = 1 000), so it is capped at n = 1 500 in the planners.

**LCO (Schilling & Doi).** For each true $p$ the procedure picks an *acceptance interval* $\{l,\dots,u\}$ of outcomes; $x$ has $p$
in its confidence set exactly when $l\le x\le u$. Every such interval whose probability reaches $1-\alpha$ is eligible;
choosing the one of **minimal span** $u-l$ at every $p$ gives the shortest possible intervals, and taking the *highest*
curve of that span gives the highest coverage. That is Sterne's rule, and it sometimes produces a confidence set with a
**gap** (not an interval; about 40% of the cases with $n\le100$). LCO repairs each gap by substituting, on the offending stretch of $p$,
the next-highest curve of the same span ($\mathrm{AC}((l'{+}1)\text{–}(u'{+}1))$ in place of $\mathrm{AC}(l'\text{–}u')$), so the intervals stay
as short as before and no coverage is given up. The paper evaluates this on a grid of $10^{-6}$; here the
transitions between curves are located **exactly** by bisection:

```{code-cell} python
import numpy as np
lo, hi = bk.limits(20, 0.10, "lco")
slo, shi = bk.limits(20, 0.10, "sterne")
print("n=20, 90%: x=0 upper limit  Sterne", round(shi[0], 4), "  LCO", round(hi[0], 4))
print("           x=6 lower limit  Sterne", round(slo[6], 4), "  LCO", round(lo[6], 4))
```

Sterne's hull for $x=0$ is $[0,0.147)$ because $[0.127,0.141)$ is missing from its confidence set; LCO keeps $[0,0.127)$ and hands the
$p$ in $[0.141,0.147)$ to $x=6$ (the paper's Figures 6 and 7). `adjust="mean"` is the paper's *mean-coverage-adjusted* LCO
(an approximate procedure whose internal level is lowered until the coverage averaged over $p$ equals $1-\alpha$); at $n=20$ it
has an average length of 0.319 at 95% against 0.325 for Wilson, with minimum coverage 92.9% against Wilson's 83.7%.

Two caveats are the paper's own: LCO limits are not perfectly monotone in $n$ (reversals up to 0.013 for $n\le100$) and not
perfectly nested across levels (two violations in 10,300 comparisons; at $n=21$ the 95% lower limit for $x=6$ is 0.132, above the 90%
one, 0.130). It also exposes a limitation of our `"bsc"`: both are exact and length-minimising in principle, but in 14 of 180 cases
($n\le60$, three levels) `bsc` has a *larger* total length than LCO (by up to 0.014, at $n=21$, $\alpha=0.10$), so LCO is the shorter exact interval there.

**OLC.** A {term}`locally correct` interval has average coverage ≥ 1 − α/2 over every {term}`coverage cycle`.
Garthwaite et al. solve, from the top down, $\frac{1}{u_i-u_{i-1}}\int_{u_{i-1}}^{u_i}P(X\ge i\mid p)\,dp=1-\alpha/2$
and mirror it for the lower tail. The integral has a closed form in incomplete beta functions, so each limit is one scalar
root. **All 540 limits of the paper's published tables (n = 1…30, 95% and 99%) are reproduced to 5·10⁻⁵.**

**Coverage adjustment.** Clopper–Pearson at level α′ ≥ α has mean coverage
$C(\alpha')=\sum_x \mathrm{BB}(x)\,[I_{U_x}-I_{L_x}]$ under a Beta weight (BB = beta-binomial pmf, $I$ = regularised
incomplete beta); α′ solves $C(\alpha')=1-\alpha$. With a *posterior* weight α′ is found per observed x.

:::{admonition} A published table is not an oracle for its own rounding
:class: note
Thulin's Table 1 lists α′ for the uniform-prior correction. Integrating his definition numerically shows **our**
α′ gives mean coverage 0.95000000, whereas the printed values give 0.95008–0.95010: the table was produced with
a ~1e-4 bisection tolerance. We assert agreement with the table to 4e-4 *and* exactness against the definition.
:::

**Concentration intervals** invert a non-asymptotic tail bound (Hoeffding, Chernoff-KL, Bernstein, empirical Bernstein), so
their coverage is ≥ 1 − α at every n and θ — useful for machine-learning and safety-critical work where "about 95%" is
not enough. They are {term}`conservative`: the {doc}`betting intervals <betting>` are the variance-adaptive way to be tighter.

### Verified against the published tables
* **Sterne (1954), p. 277:** the table of 50% and 90% limits for n = 1…10. All **260** printed limits are reproduced
  by `"sterne"` to the printed precision (two or three decimals).
* **Casella (1986), Table 1:** the lower endpoints of the whole class of shortest intervals for n = 6…15 at α = 0.05
  and 0.01 (210 cells; "±" marks a range of coincidental points). `"bsc"` lies inside the printed value or range in
  **209 of 210**, to within 1.2e-3 (nine cells sit 0.0007–0.0010 from the printed value, consistent with the paper's
  hand-run algorithm). The one exception, n = 7, α = 0.01, x = 7, is printed as 0.517; with its mirror upper limit
  u₀ = 1 − 0.517 neither x = 0 nor x = 7 would cover θ = 0.5, so coverage there would be 1 − 2/128 = 0.984 < 0.99,
  which contradicts the paper's own requirement. The library's value (0.5) has exact coverage 0.99, so the printed
  figure looks like a misprint. For n ≤ 5 Casella notes the class has one member, equal to Blyth–Still.
* **Blaker (2000), Table 1:** see {doc}`blaker`.
* **Wang (2014), Tables 1 and 2:** the n = 8 interval $C^I$ (all 18 limits, to the printed four decimals) and the total length
  $\sum_x(U-L)$ at n = 8, 20, 30 for 99, 95 and 90% (to 0.006; ours is marginally *shorter*, because the paper prints
  limits rounded outward to four decimals).
* **Wang, Yu & Zhang (2025), section 3:** the middle outcomes for n = 1 000 (a single middle point, `[0.4693, 0.5307]`) and
  n = 1 001 (two, `[0.4689, 0.5301]` and `[0.4699, 0.5311]`), and the COVID-19 heart-failure example (230 of 2 514,
  `[0.0806, 0.1035]`, which we obtain as `[0.0807, 0.1034]`, again inside the paper's outward rounding).
  The 2025 abstract's "n = 1000, x = 500" figure `[0.4689, 0.5301]` belongs to n = 1 001.
  Properties checked by exhaustive evaluation: infimum coverage equals 1 − α, symmetry, monotonicity, subset of Clopper–Pearson,
  and that raising any single lower limit by 10⁻⁶ breaks exactness.

* **Schilling & Doi (2014):** the n = 20, 90% worked example (Figures 6–8: $x=0$ upper limit 0.127, lower limit for $x=6$ of 0.141 at 90% and
  0.147 at 93.85%); **Table 1** (n = 20, all three levels: average length, minimum and mean coverage and deficit of the
  mean-adjusted LCO, **12 numbers**, and the paper's rows for Wilson, Mid-P, adjusted Wald and Wald, 48 more); **Table 2** (the reduction in average length of the
  adjusted procedure for n = 5…100 at three levels, **15 numbers**); the n = 12 comparison with Blyth–Still–Casella (non-coverage
  up to 1.88 times as large near $p=0.184$, "nearly twice as often") and the n = 21 nesting violation (the paper prints the two levels
  the wrong way round; only the order 0.130 at 90%, 0.132 at 95% is a violation). Checked by exhaustive evaluation: infimum coverage = 1 − α,
  equivariance, monotonicity in x, no gaps after the repair (120 cases), minimal length, and mean coverage at least that of `bsc`.

Most of these are pinned in `tests/test_primary_sources.py`; Wang's in `tests/test_admissible.py`, Schilling & Doi's in `tests/test_lco.py`.

## References

Sterne (1954), *Biometrika* 41 · Dümbgen (2021), arXiv:2111.12937 · Casella (1986), *Canad. J. Statist.* 14 ·
Blyth & Still (1983), *JASA* 78 · Garthwaite, Moustafa & Elfadaly (2024), *Scand. J. Statist.* 51 ·
Thulin (2014), *Scand. J. Statist.* 41 · Witting (1985); Stevens (1950), *Biometrika* 37 · Hoeffding (1963) ·
Maurer & Pontil (2009), COLT · Wang (2014), *Statist. Sinica* 24, 1389–1410 · Wang, Yu & Zhang (2025), *J. Appl. Stat.* 52, 687–701 ·
Schilling & Doi (2014), *A coverage probability approach to finding an optimal binomial confidence procedure*, *Amer. Statist.* 68, 133–145 ·
Crow (1956), *Confidence intervals for a proportion*, *Biometrika* 43, 423–435 · Reiczigel (2003), *Stat. Med.* 22, 611–621 ·
Wang, H. (2007), *Exact confidence coefficients of confidence intervals for a binomial proportion*, *Statist. Sinica* 17, 361–368.
