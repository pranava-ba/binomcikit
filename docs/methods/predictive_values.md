---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Predictive values of a diagnostic test

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


A test is described by its sensitivity $Se$ (the chance a diseased person tests positive) and specificity $Sp$ (the chance a
healthy person tests negative), each estimated from its own sample. What a patient wants to know is the **positive predictive
value** (the chance of disease given a positive test) and the **negative predictive value**, which also depend on the
prevalence $\rho$ of the disease where the test is used:

$$
\mathrm{PPV} = \frac{\rho\,Se}{\rho\,Se + (1-\rho)(1-Sp)}, \qquad
\mathrm{NPV} = \frac{(1-\rho)\,Sp}{(1-\rho)\,Sp + \rho\,(1-Se)} .
$$

Here $\rho$ is taken as known; only $Se$ and $Sp$ are uncertain.

## Use it

```{code-cell} python
import binomcikit as bk

# sensitivity 31/34, specificity 32/44, prevalence 7%
for m in ("gart-nam", "fieller", "delta", "mover-j"):
    r = bk.predictive_value_interval(31, 34, 32, 44, 0.07, 0.05, m)
    print(f"{m:9s} PPV {r['ppv'][1]:.4f}-{r['ppv'][2]:.4f}   NPV {r['npv'][1]:.4f}-{r['npv'][2]:.4f}")
```

The first four arguments are `x1, n1` (positives among the diseased) and `x0, n0` (negatives among the healthy).

| `method` | Idea |
|---|---|
| `"gart-nam"` (default) | Write PPV as $1/(1+\frac{1-\rho}{\rho}\varphi)$ with $\varphi=(1-Sp)/Se$, a ratio of two binomial proportions. Invert Gart and Nam's skewness-corrected score test for $\varphi$ and map the ends through the decreasing function. NPV is treated the same way with $\varphi=(1-Se)/Sp$. |
| `"fieller"` | The same ratio idea with Fieller's interval. |
| `"mover-j"` | The same idea with the method of variance estimates recovery applied to Jeffreys intervals for each proportion. |
| `"delta"` | The delta method on PPV (or NPV) directly. Clipped to [0, 1]. |

`bk.ratio_interval(x1, n1, x2, n2, method=)` exposes the ratio interval alone.

## Understand it

The score interval for a ratio is not symmetric on any scale, so Gart and Nam add a correction for skewness (using the third
central moment of $\hat p_1-\theta\hat p_2$): the score statistic $s_1$ is replaced by the root $s$ of
$a s^2 + s - (s_1 + a) = 0$, with $a=\mu_3/(6V^{3/2})$. The limits are the two values of $\theta$ at which the corrected statistic
equals $\pm z$. The formula used here is the one in the `ratesci` R package's skewness-corrected score code, and it was
confirmed numerically against the published example below.

In small samples the direct delta interval can run outside [0, 1] (the example's NPV upper end is 1.0008 before clipping) and has
no skewness protection; the ratio-based intervals respect the range by construction.

### Checks

The worked example of the CIfinder R package (the breast-cancer data above) is reproduced to six decimals for Gart–Nam, Fieller
and the delta method (the package's "Zhou standard" interval): PPV 0.1392 to 0.3049 and NPV 0.9773 to 0.9976 for Gart–Nam. The
Gart–Nam match depends on the skewness term and on *not* applying the $N/(N-1)$ variance factor: with that factor the limits move
in the third decimal. MOVER-J was not checked against published numbers, only for consistency with the others.

### Not implemented

The package's percentile bootstrap (its example gives PPV 0.138 to 0.309; a plain percentile bootstrap of the two counts gives
0.142 to 0.320, so the package must do something else), Walter's (1975) interval, Pepe's logit-DLR interval and the
continuity-corrected Zhou interval: their formulas were not available from an open primary source.

## References

Gart, J. J. and Nam, J. (1988). Approximate interval estimation of the ratio of binomial parameters: a review and
corrections for skewness. *Biometrics* 44, 323–338. Fieller, E. C. (1954). Some problems in interval estimation. *Journal of the
Royal Statistical Society B* 16, 175–185. Donner, A. and Zou, G. Y. (2012), the MOVER formula for a ratio; Laud, P. J. (2017) for
the Jeffreys MOVER-J variant (as named in the CIfinder documentation).
