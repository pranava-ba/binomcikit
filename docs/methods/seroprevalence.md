---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Prevalence with an imperfect test

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


A survey tests $n_1$ people and $x_1$ come back positive. If the test were perfect, $x_1/n_1$ would estimate the
prevalence and the single-proportion intervals of this package would apply. Real tests make mistakes, so the
positive rate mixes true positives with false positives:

$$
p_1 = (1-\pi)\,p_2 + \pi\,p_3 ,
$$

where $\pi$ is the prevalence, $p_2$ is the false-positive rate ($1-$ specificity) and $p_3$ the sensitivity. Both are
themselves estimated from validation samples: $x_2$ positives among $n_2$ known negatives and $x_3$ positives among
$n_3$ known positives. Solving for $\pi$ gives the Rogan–Gladen estimator

$$
\pi = \frac{p_1 - p_2}{p_3 - p_2}, \qquad p_2 \le p_1 \le p_3 .
$$

The three counts are independent binomials, so the uncertainty in $\pi$ combines three sources. The methods here follow
DiCiccio, Ritzwoller, Romano and Shaikh (2022, *Statistical Science* 37, 306–321).

## Use it

```{code-cell} python
import binomcikit as bk

# Bendavid et al. (2020), Santa Clara County: survey 50/3300,
# false positives 2/401 known negatives, true positives 103/122 known positives
x, n = (50, 2, 103), (3300, 401, 122)
print("estimate", round(bk.prevalence_estimate(x, n), 4))
for m in ("delta", "projection", "score", "phi", "lr"):
    lo, hi = bk.seroprevalence_interval(x, n, 0.05, m)
    print(f"{m:11s} [{lo:.4f}, {hi:.4f}]")
```

| `method` | What it does | Cost |
|---|---|---|
| `"delta"` | Wald interval for $\hat\pi$ from the delta method. | instant |
| `"projection"` | Clopper–Pearson boxes for the three rates with $(1-\gamma)^3 = 1-\alpha$, mapped through $\pi(p)$. Guaranteed, but wide. | instant |
| `"score"` | Inverts $(\hat\pi-\pi_0)/\widehat{\mathrm{se}}(\tilde p(\pi_0))$, the variance taken at the restricted MLE. | a few optimisations |
| `"phi"` | Inverts the linear statistic $\hat p_1-(1-\pi_0)\hat p_2-\pi_0\hat p_3$. | a few optimisations |
| `"lr"` | Inverts the likelihood-ratio statistic against $\chi^2_1$. | a few optimisations |

`x` and `n` are triples `(survey, specificity sample, sensitivity sample)`. If the survey rate falls below the
false-positive rate (or above the sensitivity) the constrained MLE sits on the boundary $\pi=0$ (or $1$) and the
estimate is clipped there.

## Understand it

**Why the delta interval is not enough.** The delta method treats $\hat\pi$ as normal with a variance estimated at the
sample rates. With $x_2 = 2$ the false-positive rate is tiny and poorly estimated, so the normal approximation is poor
near zero and the lower end of the delta interval can sit above zero even when the data are also consistent with
no infections at all (every test-inversion interval in the table below includes zero; the delta interval does not). The paper
warns that the Wald interval may perform poorly in finite samples because of discreteness and proximity to the boundary.

**Test inversion.** The inversion intervals ask, for each candidate $\pi_0$, whether the data would be surprising.
The nuisance rates are set to their maximum-likelihood values *under* $\pi=\pi_0$, which is a two-dimensional convex
optimisation for each $\pi_0$. The accepted set is an interval; its ends are found by a bracketing search starting at
$\hat\pi$ and moving towards $0$ and $1$.

**Projection.** Because $\pi(p)$ increases in $p_1$ and decreases in $p_2$ and $p_3$, the extremes of $\pi$ over the box
are at its corners, so the interval costs nothing to compute. It is conservative: the Santa Clara upper end is 0.0276
against 0.0199 for the score inversion.

### Checks against the paper

On the Santa Clara data the code gives:

| Method | Here | Paper |
|---|---|---|
| delta | [0.0026, 0.0217] | [0.003, 0.022] (Table 1) |
| projection | [0, 0.0276] | [0.001, 0.028] (Tables 1, 4) |
| score ($\tilde\pi_{n,C}$) | [0, 0.0199] | [0.000, 0.020] (Table 2) |
| linear ($\tilde\phi_{n,C}$) | [0, 0.0198] | [0.000, 0.020] (Table 2) |
| likelihood ratio | [0, 0.0201] | [0.000, 0.021] (Table 2) |

Two differences are documented, not tuned away. The paper's projection lower end of 0.001 does not follow from the stated
Clopper–Pearson box: the lower limit of $p_1$ (0.0105) is below the upper limit of $p_2$ (0.0213), so $\pi(p)$ reaches zero
on the box whether or not the ordering $p_2\le p_1$ is imposed. And the likelihood-ratio upper end is 0.0201, not 0.021.
The paper's $W_n$ may be a recentred or bootstrap version rather than the plain $\chi^2_1$ calibration used here.

### Not implemented

The paper's finite-sample valid interval (a bootstrap over a grid on the nuisance region with a Berger–Boos correction)
and the recentred statistic $\tilde R_n$ are not implemented, nor is the exact method of Cai et al. (2023). The
inversion intervals here rely on the asymptotic calibration.

## References

DiCiccio, T. J., Ritzwoller, D. M., Romano, J. P. and Shaikh, A. M. (2022). Confidence intervals for seroprevalence.
*Statistical Science* 37(3), 306–321. Bendavid, E. et al. (2020). COVID-19 antibody seroprevalence in Santa Clara County, California. *medRxiv* (the data source used
by DiCiccio et al.). Rogan, W. J. and Gladen, B. (1978).
Estimating prevalence from the results of a screening test. *American Journal of Epidemiology* 107, 71–76.
