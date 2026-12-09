# Stable and preview features

`binomcikit` 6.0.0 is a release of the **single-proportion core**. The package also contains tools for other problems; they are *preview*.

| | **Stable** | **Preview** |
|---|---|---|
| What | One binomial proportion: every `ci*`, `covp*`, `expl*`, `pconf*`, `err*` and `bayes*` function; `bk.ci`, `bk.limits`, `bk.interval`, `bk.compare`, `bk.recommend`, the 45 registry methods (`bk.list_methods()`); p-values and planning (`bk.pvalue`, `bk.sample_size`, `bk.power`, ...) | Two proportions, paired data, ratios and non-inferiority, Poisson and hypergeometric counts, prevalence from imperfect or pooled tests, PPV and NPV, privacy-protected proportions |
| Versioning | Semantic versioning: no breaking change before the next major release | May change or move in any **minor** release (see {doc}`versioning`) |
| On use | silent | one `PreviewWarning` per function and process |
| Verification | golden values, oracle packages, property tests, exact-coverage checks | tested, and checked against published tables where they exist; where a published number could not be reproduced the method page says so |

## The preview features

| Area | Functions | Guide |
|---|---|---|
| Two independent proportions | `diff_interval`, `diff_ci`, `list_diff_methods` | {doc}`methods/two_proportions` |
| Paired data | `paired_table`, `paired_test`, `paired_tests`, `paired_diff_interval`, `paired_odds_interval` | {doc}`methods/paired` |
| Ratios, non-inferiority, strata | `risk_ratio_interval`, `odds_ratio_interval`, `effect_measures`, `noninferiority_test`, `equivalence_test`, `mantel_haenszel` | {doc}`methods/ratio_noninferiority` |
| Counts | `poisson_limits`, `poisson_interval`, `hypergeom_limits`, `hypergeom_interval`, `hypergeom_N_limits`, `hypergeom_N_interval` | {doc}`methods/poisson_hypergeometric` |
| Prevalence, imperfect test | `seroprevalence_interval`, `prevalence_estimate` | {doc}`methods/seroprevalence` |
| PPV and NPV | `predictive_value_interval`, `ratio_interval` | {doc}`methods/predictive_values` |
| Pooled testing | `pooled_estimate`, `pooled_interval` | {doc}`methods/pooled_testing` |
| Private proportions | `dp_interval`, `dp_release` | {doc}`methods/differential_privacy` |

Within the stable core, two items are also best treated as preview until they have been checked against an independent implementation: the
`"ceb"` and `"ceb-exact"` methods of `bk.cibetseq` (validated by simulation only) and the randomised methods (`witting`, `uniform-noise-wilson`,
`split-wilson`), whose results depend on a seed.

## Silencing the warning

```python
import warnings
import binomcikit as bk

warnings.simplefilter("ignore", bk.PreviewWarning)   # in code
# or set the environment variable BINOMCIKIT_PREVIEW_WARNINGS=0 before importing
```

```python
bk.is_preview(bk.paired_test)   # True
bk.is_preview("ci")             # False
sorted(bk.PREVIEW)              # every preview function
```

## How a feature becomes stable

When its method has been checked against an independent reference (a published table, an oracle package or exhaustive enumeration), its
page has no unresolved "not reproduced" note, and the project has settled its API, the changelog of a minor release names it stable and the
warning goes away. Nothing becomes stable by default.
