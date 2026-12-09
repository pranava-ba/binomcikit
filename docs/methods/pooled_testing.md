---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Prevalence from pooled testing

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


When a condition is rare, it is cheaper to mix samples from $m$ individuals and test the mixture once. A pool is positive if
any member is. With individual prevalence $p$ and an error-free test, each of $n$ pools of size $m$ is positive with
probability $\pi = 1-(1-p)^m$, so the number of positive pools $x$ is binomial$(n,\pi)$ and $p = 1-(1-\pi)^{1/m}$. The data may
mix several pool sizes: $n_i$ pools of size $m_i$, of which $x_i$ are positive.

## Use it

```{code-cell} python
import binomcikit as bk

# Brookmeyer's HIV example: 700 samples in 7 pools of 100, 4 pools positive
for method in ("mle", "gart", "firth"):
    print(f"{method:6s} {bk.pooled_estimate(4, 7, 100, method):.5f}")

for method in ("exact", "lr", "score", "wald"):
    lo, hi = bk.pooled_interval(4, 7, 100, 0.05, method)
    print(f"{method:6s} [{lo:.5f}, {hi:.5f}]")

# unequal pools: 3 of 8 pools of 20 and 2 of 8 pools of 5 are positive
print(bk.pooled_estimate([3, 2], [8, 8], [20, 5], "firth"))
```

| `pooled_estimate(method=)` | What it is |
|---|---|
| `"mle"` | Maximum likelihood. Biased upward (by about 240% in the example below) and equal to 1 if every pool is positive. |
| `"firth"` (default) | Firth's bias-reducing modified score $S(p)-I(p)\,b(p)=0$, with $b$ the first-order bias of the MLE. Always defined. |
| `"burrows"` | Burrows' estimator $1-\big((n-x+a)/(n+a)\big)^{1/m}$, $a=(m-1)/(2m)$; one pool size only. |
| `"gart"` | The MLE minus its estimated bias. Undefined when every pool is positive. |

| `pooled_interval(method=)` | What it is |
|---|---|
| `"exact"` | Clopper–Pearson interval for the pool-level proportion $\pi$, mapped through $p=1-(1-\pi)^{1/m}$; guaranteed coverage; one pool size only. |
| `"lr"` | Profile-likelihood interval. |
| `"score"` | Inverts the score test $S(p)^2/I(p)\le z^2$. |
| `"wald"` | MLE $\pm\,z/\sqrt{I(\hat p)}$. |

## Understand it

**Why the MLE is biased.** The likelihood sees only whether a pool contains a case, not how many, and the map from $\pi$ to $p$
is concave, so the MLE overshoots on average. In Brookmeyer's design the MLE's expected value at its own estimate is 3.4 times the truth.

**Firth's correction.** Instead of $S(p)=0$, solve $S(p)-I(p)b(p)=0$ (Firth 1993). It is preventative: it gives a finite
answer even when every pool is positive. For equal pool sizes it reduces algebraically to Burrows' estimator, whose
$(1-p)^m = \dfrac{2m(n-x)+m-1}{2mn+m-1}$ is "the MLE with about half an extra negative pool". For unequal pool sizes it is the natural
extension that Burrows' derivation does not give.

The score function derived from the likelihood is $S(p)=\dfrac{1}{1-p}\sum_i\big(\dfrac{m_i x_i}{1-(1-p)^{m_i}}-m_in_i\big)$, the information is
$I(p)=\sum_i \dfrac{m_i^2 n_i (1-p)^{m_i-2}}{1-(1-p)^{m_i}}$ and the bias is
$b(p)=\dfrac{1}{2I(p)^2}\sum_i \dfrac{m_i^2(m_i-1)n_i(1-p)^{m_i-3}}{1-(1-p)^{m_i}}$ (Walter, Hepworth and others; as given by Hepworth and
Biggerstaff 2017).

### Checks against the paper

Hepworth and Biggerstaff (2017) report these numbers and all of them are reproduced by exact enumeration of the outcomes:

| Quantity | Here | Paper |
|---|---|---|
| Brookmeyer MLE, 4 of 7 pools of 100 | 0.00844 | 0.00844 |
| relative bias of the MLE at $p=\hat p$ | 242.7% | 243% |
| Burrows (= Firth) | 0.43% | 0.43% |
| Gart | −1.81% | −1.81% |
| $\psi$ ($P$(all pools positive) $=0.05$): 8×20 + 8×5 pools | 0.2108 | 0.211 |
| $\psi$: 5×5, 5×10, 5×25, 6×50 | 0.1834 | 0.183 |
| $\psi$: 7×100 | 0.01050 | 0.0105 |
| bias at $\psi$, Firth / Gart (7×100) | +0.169% / −2.396% | +0.17% / −2.39% |
| Gart's bias at $\psi$ (5×5, 5×10, 5×25, 6×50) | −1.457% | 1.46% |

For Gart's estimator, the all-positive outcome is filled with Firth's value, as in the paper's evaluation. The score function
printed in the extracted text of the paper has a garbled sign; the version above is derived from the log-likelihood and checked by
numerical differentiation.

### What is not here

The paper covers point estimation only. The intervals above are standard likelihood and exact constructions, tested
for their defining equations and (for `"exact"`) coverage, not taken from a paper: they are not bias-corrected, and there is no
Firth-based interval, no allowance for test misclassification, and no exact interval for unequal pool sizes (Hepworth 1996, 2005).

## References

Hepworth, G. and Biggerstaff, B. J. (2017). Bias correction in estimating proportions by pooled testing. *Journal of Agricultural,
Biological and Environmental Statistics* 22, 602–614. Firth, D. (1993). Bias reduction of maximum likelihood estimates. *Biometrika*
80, 27–38. Burrows, P. M. (1987). Improved estimation of pathogen transmission rates by group testing. *Phytopathology* 77, 363–365.
Brookmeyer, R. (1999). Analysis of multistage pooling studies of biological specimens for estimating disease incidence and
prevalence. *Biometrics* 55, 608–612.
