# Choosing a method

## First: what is your problem?

`binomcikit` covers more than one proportion. Find your situation, then follow the link. Rows marked *(preview)* are outside the stability promise ({doc}`preview`).

| You have… | Use | Guide |
|---|---|---|
| **One proportion**: x successes in n trials | `bk.ci`, `bk.interval` (the table below) | this page, {doc}`methods/index` |
| One proportion and you want a guarantee, the shortest exact interval, or to peek while data arrive | the 45 extended methods (`bk.list_methods()`) | {doc}`methods/extended`, {doc}`methods/extended_exact`, {doc}`methods/betting` |
| **Two independent groups** (A/B test, two treatments) | `bk.diff_interval` | {doc}`methods/two_proportions` *(preview)* |
| A **ratio or odds ratio**, non-inferiority or equivalence, or **strata** | `bk.risk_ratio_interval`, `bk.odds_ratio_interval`, `bk.noninferiority_test`, `bk.mantel_haenszel` | {doc}`methods/ratio_noninferiority` *(preview)* |
| **The same subjects twice** (before/after, two tests or two models on one test set) | `bk.paired_test`, `bk.paired_diff_interval` | {doc}`methods/paired` *(preview)* |
| **Counts** (events per unit time, defects, a population size from capture–recapture) | `bk.poisson_interval`, `bk.hypergeom_interval` | {doc}`methods/poisson_hypergeometric` *(preview)* |
| A **survey with an imperfect test** (prevalence from sensitivity and specificity samples) | `bk.seroprevalence_interval` | {doc}`methods/seroprevalence` *(preview)* |
| A **diagnostic test's PPV or NPV** | `bk.predictive_value_interval` | {doc}`methods/predictive_values` *(preview)* |
| **Pooled (group) tests** | `bk.pooled_estimate`, `bk.pooled_interval` | {doc}`methods/pooled_testing` *(preview)* |
| A proportion **released with privacy noise** | `bk.dp_interval` | {doc}`methods/differential_privacy` *(preview)* |
| To **size a study** or plan a width | `bk.sample_size`, `bk.power`, `bk.prob_width` | {doc}`planning` |
| To **choose by measurement** | `bk.compare`, `bk.recommend` | {doc}`access_layer`, {doc}`evaluating_intervals` |

## One proportion: which interval?

*Which of the thirteen original intervals should I use?* The short answer for most real work:
**use Wilson (Score)**; reach for the others for specific reasons. The 45 extended methods are listed in
{doc}`methods/extended`.

| method | use it when | avoid it when | call |
|---|---|---|---|
| **Wilson (Score)** | **almost always** — the recommended default; small *n*; θ near 0 or 1 | you specifically need an interval centred on p̂, or guaranteed ≥-nominal {term}`coverage` | `bk.ci(n=…)` (it's the default) |
| **Wald** | teaching; a quick baseline; large *n* with {term}`theta` near 0.5 | small *n*; θ near 0 or 1 ({term}`coverage` dips; {term}`zero-width interval`s) | `bk.ci(n=…, method="wald")` |
| **Agresti–Coull** | you want Wald's simplicity *and* reliable coverage | — (a solid general default) | `method="agresti-coull"` |
| **ArcSine** | θ in the interior (≈ 0.2–0.8); a variance-stabilised interval | small counts / θ near 0 or 1 (collapses to a point that excludes the observed value) | `bk.ci(n=…, method="arcsine")` |
| **Logit-Wald** | extreme p̂; you want limits that never leave (0, 1) or collapse; log-odds modelling | you need the *tightest* interval (it runs slightly conservative / wide) | `bk.ci(n=…, method="logit")` |
| **Wald-T** | you want Wald's simple form with a principled small-sample (Student-*t*) fix | θ near 0 or 1 (over-covers heavily) | `bk.ci(n=…, method="waldt")` |
| **Likelihood-ratio** | you want excellent coverage (≈ Wilson) from a principled test-inversion; regulated work | you need a closed-form / fastest interval, or a CC variant (it has none) | `bk.ci(n=…, method="lr")` |
| **Blaker** (exact, *new*) | you want an exact guarantee (coverage ≥ 1 − α) **with less width than Clopper–Pearson** | you need a closed-form / fastest interval | `bk.ci(n=…, method="blaker")` |
| **Clopper–Pearson** (exact) | you must **guarantee** coverage ≥ 1 − α (regulated / safety-critical) | you care about width (Blaker dominates it — same guarantee, narrower) | `bk.ci(n=…, method="exact")` |
| **Mid-P** (exact) | you want most of the exact guarantee with less width | you need the hard ≥-nominal guarantee (Mid-P can dip slightly below) | `bk.ci(n=…, method="midp")` |
| **Bayesian / Jeffreys** | you want a probability statement about θ; excellent coverage (Jeffreys); or the wider Bayesian toolbox | you need a purely frequentist guarantee and won't state a prior | `bk.ci(n=…, method="jeffreys")` |
| **Bootstrap (smooth)** (*new*) | you want a simulation-based interval that still behaves near x = 0, n | you want the fastest / closed-form option, or third-party-oracle-verified results | `bk.ci(n=…, method="boot")` |
| **Bootstrap (percentile / BCa)** | you specifically want the textbook nonparametric bootstrap | x is near 0 or n (collapses to zero width) | `bk.ciboot(n, alpha, kind="percentile")` |

## Let the package choose
You don't have to take a rule of thumb on faith. Two access-layer helpers turn this guide into code:

```python
import binomcikit as bk

bk.compare(x=3, n=20)            # every method's interval for your data, narrowest first
bk.recommend(n=20, by="length") # rank methods by measuring them on the metric engine
```

`recommend` measures each method's true {term}`coverage` and {term}`expected length` over the whole
range of θ and ranks them — narrowest **among adequately-covering** methods, closest to nominal, or
highest guaranteed coverage. Choosing a method by *measuring* it on your own problem is the whole point
of this package; the underlying `covp*` / `length*` families are described in
{doc}`evaluating_intervals`.
