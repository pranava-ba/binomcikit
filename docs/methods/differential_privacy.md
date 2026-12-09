---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Proportions released under differential privacy

:::{admonition} Preview
:class: warning
This page documents a **preview** feature: it is tested, but it is outside the stability promise and may change in a minor release. See {doc}`../preview`.
:::


To protect the people in a data set, a steward may release not the sample proportion but a *noisy* one. Under the Laplace
mechanism (pure $\varepsilon$-differential privacy) the release is $p^*=\hat p+\eta$ with $\eta\sim\mathrm{Laplace}(0,\,1/(n\varepsilon))$;
under the discrete Gaussian mechanism (Rényi differential privacy) noise with variance parameter $\sigma^2$ is added to the
*count* before dividing by $n$. Either way the analyst sees only $p^*$ and $n$, and wants an interval for the population
probability $p$. Treating $p^*$ as if it were a sample proportion ignores the noise, which is large when $n$ or $\varepsilon$ is small.

## Use it

```{code-cell} python
import binomcikit as bk

# a release of 0.27 from n = 200 people with epsilon = 0.5
for m in ("wald-dp", "wilson-dp", "bayes-uniform", "bayes-jeffreys", "exact"):
    lo, hi = bk.dp_interval(0.27, 200, 0.05, m, "laplace", epsilon=0.5)
    print(f"{m:15s} [{lo:.4f}, {hi:.4f}]")

# the same count under the discrete Gaussian mechanism, sigma^2 = 2 (the release must be a whole count / n)
print(bk.dp_interval(54 / 200, 200, 0.05, "bayes-uniform", "gaussian", sigma2=2.0))

# simulate a release
print(bk.dp_release(54, 200, epsilon=0.5, rng=1))
```

| `method` | What it does |
|---|---|
| `"bayes-jeffreys"` (default) | The equal-tailed posterior interval for $p$ given $p^*$, with a Jeffreys $\mathrm{Beta}(\tfrac12,\tfrac12)$ prior. The paper's favourite. |
| `"bayes-uniform"` | The same with a uniform prior. |
| `"exact"` | A Clopper–Pearson-style interval: the limits are the values of $p$ at which $p^*$ is exactly an $\alpha/2$ tail of its noisy sampling distribution. |
| `"wald-dp"` | Wald interval using $p^*$ and the variance $\hat p(1-\hat p)/n+2/(n^2\varepsilon^2)$; Laplace only. |
| `"wilson-dp"` | Wilson-type interval from the same variance; Laplace only. |

## Understand it

**The posterior.** The noisy release depends on the unseen sample proportion $\hat q=k/n$, which in turn depends on $p$:
$f(p^*\mid q)=\sum_{k=0}^{n} f(p^*\mid k/n)\binom{n}{k}q^k(1-q)^{n-k}$, with $f(p^*\mid k/n)=\tfrac{n\varepsilon}{2}e^{-n\varepsilon|p^*-k/n|}$ for the
Laplace mechanism and $\propto e^{-(np^*-k)^2/(2\sigma^2)}$ for the discrete Gaussian. Multiplying by the prior and normalising gives the posterior,
and the interval is its $\alpha/2$ and $1-\alpha/2$ quantiles. The paper samples this with a Gibbs sampler; here it is computed by deterministic
quadrature (in the variable $\varphi$ with $q=\sin^2\varphi$, which makes the Jeffreys prior flat), so the answer is reproducible.
With no noise it reduces to the Beta posterior quantiles (tested to $10^{-6}$).

**The exact interval.** For a candidate $p$, the upper tail $P_p(p^*\ge p^*_{\rm obs})=\sum_k\binom nk p^k(1-p)^{n-k}\,P(\text{noise}\ge p^*_{\rm obs}-k/n)$ increases in $p$, so the lower limit is where it
crosses $\alpha/2$, and symmetrically for the upper limit. The paper estimates these tails by simulating $1000\times5000$ releases; here they are computed in closed
form (Laplace tail, or a sum over the discrete Gaussian), so there is no Monte Carlo error. Because the tail construction is the usual
test-inversion argument, coverage is at least $1-\alpha$ for every $p$ (checked by simulation). With vanishing Laplace noise the
exact interval tends to the **mid-P** interval (half of the symmetric noise lies on each side of the observation), which is verified to $10^{-9}$; with vanishing
discrete Gaussian noise it tends to Clopper–Pearson.

**Why not Wald-DP and Wilson-DP?** They treat $(p^*-p)^2/\mathrm{Var}(p^*)$ as chi-squared with one degree of freedom, which it is not (the noise is not
normal), and they can leave $[0,1]$; the paper finds their coverage dips below nominal, so they are included for comparison. The results here
are clipped to $[0,1]$.

### Checks

The paper reports simulation results only (its coverage figures), so there are no tabulated values to reproduce. The checks are the limiting
cases above, the defining tail equations of the exact interval, the Wilson-DP quadratic (9), the Laplace tail against numerical integration,
exact-interval coverage by simulation under both mechanisms, and near-nominal coverage of the Bayesian interval.

The paper notes two things this implementation also does: it uses the *unclipped* release for the Bayesian and exact intervals, and it assumes $n$ is known. Its
discussion of releases clipped to $[0,1]$ (truncated noise) is not implemented. The paper's equations (17)–(18) say "smallest" and "largest" where the
Clopper–Pearson logic it describes needs the opposite; the code follows the logic. The exact interval for the discrete Gaussian mechanism is an extension: the paper gives only the Bayesian one there.
The second paper named in the project's task list (Hall et al., 2026) could not be found, so its methods are not implemented.

## References

Kao, H.-C. and Reiter, J. P. (2025). Interval estimation for binomial proportions under differential privacy. arXiv:2511.02227 (v3, 2026).
Canonne, C., Kamath, G. and Steinke, T. (2022). The discrete Gaussian for differential privacy. *Journal of Privacy and Confidentiality* 12(1).
Mironov, I. (2017). Rényi differential privacy. *IEEE Computer Security Foundations Symposium*, 263–275.
