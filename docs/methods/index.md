# Methods

One page per confidence-interval method. Each page has two parts — **Use it** (how to call it)
and **Understand it** (the maths behind it) — and links every technical term to the
{doc}`../glossary`. New to the topic? Start with {doc}`../foundations/index`; not sure which to use?
see {doc}`../method_selection`.

## At a glance

| Method | `method=` | Type | In one line |
|---|---|---|---|
| {doc}`Wald <wald>` | `"wald"` | approx. | the textbook interval; a teaching baseline that under-covers |
| {doc}`Wilson (Score) <wilson>` | `"wilson"` | approx. | **the recommended default** — good coverage, never collapses |
| {doc}`ArcSine <arcsine>` | `"arcsine"` | approx. | variance-stabilised; good in the interior, fails at the edges |
| {doc}`Logit-Wald <logit>` | `"logit"` | approx. | on the log-odds scale; stays in (0, 1), mildly conservative |
| {doc}`Wald-T <waldt>` | `"waldt"` | approx. | Wald with a Student-*t* small-sample correction |
| {doc}`Likelihood-ratio <lr>` | `"lr"` | approx. | test-inversion; coverage ≈ Wilson, computed numerically |
| {doc}`Clopper–Pearson <exact>` | `"exact"` | exact | guaranteed coverage ≥ 1 − α, but the widest |
| {doc}`Mid-P <exact>` | `"midp"` | exact | a leaner exact interval (less conservative than CP) |
| {doc}`Blaker <blaker>` ⭐ | `"blaker"` | exact | **new** — the guarantee of CP, but never wider |
| {doc}`Bayesian <bayes>` | `"bayes"` | Bayesian | Beta-posterior credible interval (quantile + HPD) |
| {doc}`Jeffreys <bayes>` | `"jeffreys"` | Bayesian | Bayesian with the Beta(½, ½) prior; excellent coverage |
| {doc}`Bootstrap <bootstrap>` ⭐ | `"boot"` | simulation | **new** — smooth resampling; fixes the naive bootstrap's collapse at x = 0, n |

**45 more methods** — {doc}`extended` (the hub), {doc}`extended_approx`, {doc}`extended_exact` and {doc}`betting` — add Pratt (and Vollset's mean Pratt), Andersson–Nerman, Guan's generalised score, Blyth–Still Wald, level-tuned Wilson/Agresti–Coull/logit/Clopper–Pearson, Sterne, Blyth–Still–Casella, Wang's admissible (refined Clopper–Pearson), Schilling–Doi's length/coverage optimal (LCO), the optimal locally correct interval, higher-order likelihood, coverage-adjusted Clopper–Pearson, the Pires & Amado family, concentration bounds and anytime-valid betting intervals, every one verified against an independent oracle.

**Counts that are not proportions?** {doc}`poisson_hypergeometric` gives exact, mid-P, score, Jeffreys, locally correct and admissible intervals for a Poisson mean, and exact and admissible intervals for a hypergeometric count (finite-population audits) and for a population size (capture–recapture).

**The same subjects measured twice?** {doc}`paired` gives nineteen tests for two *paired* proportions (McNemar and its relatives, exact and unconditional tests) and score, Wald and exact conditional intervals; it is the right analysis for comparing two models on the same test questions.

**Ratios, non-inferiority and stratified tables?** {doc}`ratio_noninferiority` gives risk-ratio and odds-ratio intervals (Katz, Woolf, score, exact), Farrington–Manning non-inferiority and TOST equivalence tests, and a Mantel–Haenszel stratified analysis.

**Prevalence from an imperfect test?** {doc}`seroprevalence` corrects a survey's positive rate for the test's false-positive and false-negative rates (Rogan–Gladen) and gives delta, projection, score, linear-statistic and likelihood-ratio intervals; the Santa Clara serosurvey is the worked example.

**Predictive values of a diagnostic test?** {doc}`predictive_values` gives PPV and NPV intervals from sensitivity, specificity and a known prevalence (Gart–Nam, Fieller, MOVER-J, delta).

**Samples tested in pools?** {doc}`pooled_testing` estimates the individual prevalence from pooled (group) tests, with Firth's bias-corrected estimator (equal to Burrows' for equal pools) and exact, likelihood-ratio, score and Wald intervals.

**A proportion released with privacy noise?** {doc}`differential_privacy` gives Bayesian, exact and Wald/Wilson-style intervals for a proportion released under the Laplace or discrete Gaussian mechanism.

**Two groups instead of one?** {doc}`two_proportions` gives intervals for the difference of two independent proportions (Newcombe, Miettinen–Nurminen, Mee, Agresti–Caffo, Wald, and the exact unconditional Chan–Zhang, Agresti–Min and Santner–Snell, the elliptically optimal interval, and Cao et al.'s optimal exact MP intervals).

Agresti–Coull is available as `method="agresti-coull"` (adjusted Wald). The wider Bayesian toolbox
(Bayes factors, empirical Bayes, posterior predictive) has its own page: {doc}`../bayesian_toolbox`.

```{toctree}
:hidden:
:maxdepth: 1

wald
wilson
arcsine
logit
waldt
lr
exact
bayes
blaker
bootstrap
extended
properties
two_proportions
poisson_hypergeometric
paired
ratio_noninferiority
seroprevalence
predictive_values
pooled_testing
differential_privacy
```
