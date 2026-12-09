---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Poisson and hypergeometric counts

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


A proportion is not the only discrete quantity whose interval has to cope with {term}`discreteness`. Two close relatives
share the binomial's saw-toothed coverage and the same remedies, and `binomcikit` handles them with the same
machinery:

* a **Poisson count** $x\sim\mathrm{Poisson}(\lambda)$ — events in an exposure, a rare-event tally, defects per batch;
* a **hypergeometric count** — a sample of $n$ drawn *without replacement* from a finite population of $N$ — either to learn how
  many items $M$ have an attribute (an audit, a survey), or, in *capture–recapture*, how large the population $N$ is.

All the intervals below are two-sided $(1-\alpha)$ intervals built from two one-sided tails of $\alpha/2$. The `alpha` argument is the
*two-sided* level, as everywhere else in the package.

## Use it — Poisson mean

```{code-cell} python
import numpy as np
import pandas as pd
import binomcikit as bk

rows = {m: bk.poisson_interval(5, 0.05, m) for m in ["garwood", "mid-p", "score", "jeffreys", "lac", "admissible"]}
pd.DataFrame(rows, index=["lower", "upper"]).T.round(3)
```

| `method=` | What it is | Guarantee |
|---|---|---|
| `"garwood"` | the exact (Clopper–Pearson-type) interval, $\tfrac12\chi^2_{\alpha/2,\,2x}$ to $\tfrac12\chi^2_{1-\alpha/2,\,2x+2}$ | exact, conservative |
| `"mid-p"` | mid-P: half the probability of the observed count in each tail | approximate, close to nominal |
| `"score"` | Barker's score interval $x+\tfrac{z^2}{2}\pm z\sqrt{x+z^2/4}$ | approximate; under-covers the lower tail |
| `"jeffreys"` | $\mathrm{Gamma}(x+\tfrac12,1)$ quantiles | approximate, slightly liberal |
| `"lac"` | **locally correct** (Garthwaite, Elfadaly & Moustafa 2026): the *shortest* interval whose coverage averages to the nominal level between every pair of coverage spikes | locally correct |
| `"admissible"` | Wang, Yu & Zhang (2025): Garwood shrunk outcome by outcome until it cannot be shortened | exact, admissible |

`bk.poisson_limits(x_max, alpha, method)` returns the limits for every count $0..x_{\max}$ at once (the `"lac"` and
`"admissible"` limits are built sequentially, so a table is also the cheapest way to get a single value).

```{code-cell} python
lo, hi = bk.poisson_limits(50, 0.05, "lac")
g_lo, g_hi = bk.poisson_limits(50, 0.05, "garwood")
print("zero events: Garwood upper limit", round(g_hi[0], 3), "(= -ln(alpha/2));  LAC", round(hi[0], 3))
print("x = 50: Garwood", (round(g_lo[50], 2), round(g_hi[50], 2)), "  LAC", (round(lo[50], 2), round(hi[50], 2)))
```

For an exposure of $k$ units (the sum of $k$ iid Poisson counts is $\mathrm{Poisson}(k\lambda)$), divide the limits by $k$ to get an
interval for the rate per unit. The earthquake example of Wang et al. (1 522 magnitude-6 earthquakes in 11 years) gives, for the
admissible interval, 131.50 to 145.42 per year.

## Use it — a count of items in a finite population

```{code-cell} python
N, n = 500, 40                        # population size and sample size
lo, hi = bk.hypergeom_limits(N, n, 0.05, "admissible")
elo, ehi = bk.hypergeom_limits(N, n, 0.05, "exact")
print("x = 8 of 40 flawed -> M in", (int(lo[8]), int(hi[8])), "admissible;", (int(elo[8]), int(ehi[8])), "exact (Konijn)")
print("as a proportion of the population:", round(lo[8] / N, 3), "to", round(hi[8] / N, 3))
```

`bk.hypergeom_interval(x, N, n, alpha, method)` gives one interval. For a very large $N$ this converges to the binomial
interval of $M/N$ — sampling 40 of a million is binomial sampling in all but name.

**Capture–recapture.** $M$ animals were marked and released; a later sample of $n$ contained $x$ marked ones. What is the
population size $N$? The classical Lincoln–Petersen estimate is $Mn/x$ with an approximate interval whose real confidence
coefficient can be far below nominal:

```{code-cell} python
lo, hi = bk.hypergeom_N_limits(194, 201, 0.05, "admissible")     # people who inject drugs, Appalachia
print("M=194 marked, n=201 recaptured, x=21 marked:  N in", (int(lo[21]), int(hi[21])))
print("Lincoln-Petersen estimate:", round(194 * 201 / 21), " with the published interval [1147, 2567]")
```

That interval, [1 147, 2 567], has a confidence coefficient of only 0.7121 (Wang 2015, as reported by Wang et al. 2025); the admissible
interval keeps the full 95%. With $x=0$ recaptures the upper limit is infinite — nothing was recaptured, so the
population could be arbitrarily large.

## Understand it

**The same discreteness, in three guises.** For a binomial proportion the coverage of an interval is a saw-tooth in $p$; for a Poisson
mean it is a saw-tooth in $\lambda$ and for the hypergeometric it is a saw-tooth on the *integers* $M$ or $N$. The Garwood
and Konijn intervals are conservative for the same reason Clopper–Pearson is: they put the *whole* of each spike above the
nominal level.

**LAC (locally correct).** An upper limit $u_x$ is *locally correct* at level $1-a$ if the one-sided coverage
$C(\lambda)=P(X\ge i\mid\lambda)$, averaged over the stretch $(u_{i-1},u_i]$ on which it applies, is at least $1-a$. LAC takes the
smallest limits satisfying this with equality,
$$\frac{1}{u_i-u_{i-1}}\int_{u_{i-1}}^{u_i}P(X\ge i\mid\lambda)\,d\lambda=1-a,$$

working *backwards* from a large count $N$ (default 1 000, started at the mid-P limit, whose influence fades quickly as $i$ falls) and, for
the lower limits, *forwards* from $l_0=0$. For a Poisson mean the integral is closed-form:
$\int_0^u P(X\ge i\mid t)\,dt = u\,P(i,u)-i\,P(i+1,u)$ with $P(\cdot,\cdot)$ the regularised incomplete gamma function, so each limit is
one scalar root. The same construction gives the binomial `"olc"` interval ({doc}`extended_exact`).

```{code-cell} python
from binomcikit import poisson as pz

lo, hi = bk.poisson_limits(60, 0.05, "lac")
avg = [(pz._int_upper(i, hi[i]) - pz._int_upper(i, hi[i - 1])) / (hi[i] - hi[i - 1]) for i in range(1, 61)]
print("average coverage between spikes, upper tail, i=1..60: min", round(min(avg), 9), " max", round(max(avg), 9), " (target 0.975)")
```

**Admissible (Wang).** Exactly as for the binomial ({doc}`extended_exact`), start from the exact interval and shorten one outcome at a
time — for a Poisson mean in the order $x=0,1,2,\dots$ (the lengths grow with $x$, so one cannot start from the top) — keeping
the infimum coverage at least $1-\alpha$ and the limits monotone. The infimum coverage over the infinite parameter space is attained just
outside the limits, and (Wang et al. 2025, eq. 8) only the few such points where the coverage function *changed* need
re-checking, which is what makes the construction fast. For the hypergeometric parameters the limits are integers, so "just outside" means
$L-1$ and $U+1$; for $M$ the symmetry $U(x)=N-L(n-x)$ halves the work and for $N$ the limits are non-increasing in $x$.

### Verified against the published tables
* **Garthwaite, Elfadaly & Moustafa (2026), Tables 1 and 2:** the one-sided 97.5% and 99.5% limits $u_0,u_5,u_{50},l_5,l_{50}$ for Garwood, mid-P, score,
  Jeffreys and LAC (**50 values**), the **average coverages** over $(u_0,u_5)$, $(u_5,u_{50})$, $(0,l_5)$, $(l_5,l_{50})$ for all five (20 values), and the
  ranking of the weighted average lengths of two-sided 95% intervals (the printed absolute values use a Gamma(1.13, 0.25) weight with rounded
  parameters and sit about 0.012 above ours; the ratios between methods agree to 2·10⁻⁴). Also verified: LAC's average coverage between spikes is
  $1-a$ to $10^{-9}$ for 60 cycles in each tail and at three levels.
* **Wang, Yu & Zhang (2025):** admissible Poisson intervals at $x=0$ ($[0,3.4539]$), $x=1$ ($[0.0512,5.4912]$), $x=1000$ ($[938.9730,1063.1255]$) and for the 1 522
  earthquakes ($[1446.4878,1599.6406]$, against Garwood's $[1446.4878,1600.4315]$); the ISO 9001 survey ($N=150\,143$, $n=493$, $x=355$): $M\in[101\,837,113\,954]$
  (13 s here, 3.5 min in the paper's R code); and the capture–recapture example above, $N\in[1\,293,2\,893]$. Brute force over *every* integer parameter value confirms
  exactness, symmetry/monotonicity, being a subset of the exact interval, and that raising any single limit by one breaks exactness.

Tests: `tests/test_poisson.py`, `tests/test_hypergeom.py`. The large examples (x = 1 000 and 1 522, N = 150 143) run with `BINOMCIKIT_SLOW=1`.

## References

Garwood (1936), *Fiducial limits for the Poisson distribution*, *Biometrika* 28, 437–442 · Barker (2002), *A comparison of nine confidence intervals for a Poisson parameter when the expected number of events is ≤ 5*, *Amer. Statist.* 56, 85–89 · Konijn (1973), *Statistical Theory of Sample Survey Design and Analysis*, North-Holland · Wang (2015), *Exact optimal confidence intervals for hypergeometric parameters*, *J. Amer. Statist. Assoc.* 110, 1491–1499 · Garthwaite, Elfadaly & Moustafa (2026),
*Locally correct confidence intervals for discrete sampling distributions*, *Statist. Neerlandica* 80, e70034 · Wang, Yu & Zhang (2025), *Fast algorithms of computing admissible
intervals for discrete distributions with single parameter*, *J. Appl. Stat.* 52, 687–701 · Wang (2014), *Statist. Sinica* 24, 1389–1410.
