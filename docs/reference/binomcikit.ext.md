# `ext` — extended methods

```{eval-rst}
.. module:: binomcikit.ext
```

45 interval methods beyond the original R `proportion` port, each a *limit-producer* with the same contract as the
`ci*` functions: `ci<name>(n, alp)` returns the `(n+1)`-row table and `ci<name>x(x, n, alp)` one row. See
{doc}`../methods/extended` for the narrative, the verification record and guidance on choosing, and `bk.list_methods()` for the live table.

## Closed-form and corrected approximations

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.ciprat
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cimeanprat
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.ciandnerman
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.ciguan
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.ciwaldbs
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cicloglog
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.ciprobit
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cimodwilson
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cimodjeffreys
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cipoisson
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cifreemantukey
```

```{eval-rst}
.. autofunction:: binomcikit.ext.closed_form.cisoc
```

## Level-tuned intervals

```{eval-rst}
.. autofunction:: binomcikit.ext.tuned.tune_gamma
```

```{eval-rst}
.. autofunction:: binomcikit.ext.tuned.citunedwilson
```

```{eval-rst}
.. autofunction:: binomcikit.ext.tuned.citunedac
```

```{eval-rst}
.. autofunction:: binomcikit.ext.tuned.citunedlogit
```

```{eval-rst}
.. autofunction:: binomcikit.ext.tuned.citunedcp
```

## Concentration (non-asymptotic) intervals

```{eval-rst}
.. autofunction:: binomcikit.ext.bounds.cihoeffding
```

```{eval-rst}
.. autofunction:: binomcikit.ext.bounds.cikl
```

```{eval-rst}
.. autofunction:: binomcikit.ext.bounds.cibernstein
```

```{eval-rst}
.. autofunction:: binomcikit.ext.bounds.ciempbern
```

## Likelihood family

```{eval-rst}
.. autofunction:: binomcikit.ext.likelihood.cicressieread
```

```{eval-rst}
.. autofunction:: binomcikit.ext.likelihood.cilrstar
```

## Exact, optimal and randomised

```{eval-rst}
.. autofunction:: binomcikit.ext.admissible.ciadmissible
```

```{eval-rst}
.. autofunction:: binomcikit.ext.lco.cilco
```

```{eval-rst}
.. autofunction:: binomcikit.ext.exact.cisterne
```

```{eval-rst}
.. autofunction:: binomcikit.ext.exact.cibsc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.exact.ciolc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.exact.ciwitting
```

## Adjusted and noise-smoothed

```{eval-rst}
.. autofunction:: binomcikit.ext.adjusted.cigcp
```

```{eval-rst}
.. autofunction:: binomcikit.ext.adjusted.ciunifwilson
```

```{eval-rst}
.. autofunction:: binomcikit.ext.adjusted.cisplitwilson
```

## Pires & Amado (2008)

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.ciscorecc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.ciwaldi
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.ciwaldicc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.ciwaldrec
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.ciwaldreccc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.cibootp
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.cibootpcc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.cibcp
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.cibcpcc
```

```{eval-rst}
.. autofunction:: binomcikit.ext.pires.ciarcsineans
```

## Betting and anytime-valid

```{eval-rst}
.. autofunction:: binomcikit.ext.betting.cimixture
```

```{eval-rst}
.. autofunction:: binomcikit.ext.betting.cinormalmix
```

```{eval-rst}
.. autofunction:: binomcikit.ext.betting.cibetting
```

```{eval-rst}
.. autofunction:: binomcikit.ext.betting.cibetseq
```

## Criteria

```{eval-rst}
.. autofunction:: binomcikit.ext.criteria.locally_correct
```

```{eval-rst}
.. autofunction:: binomcikit.ext.criteria.prior_expected_width
```

```{eval-rst}
.. autofunction:: binomcikit.ext.criteria.interval_score
```

```{eval-rst}
.. autofunction:: binomcikit.ext.criteria.expected_interval_score
```

```{eval-rst}
.. autofunction:: binomcikit.ext.criteria.integrated_interval_score
```

