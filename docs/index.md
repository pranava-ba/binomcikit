# binomcikit

```{raw} html
<div style="text-align:center; margin-bottom:1.5rem">
  <p style="font-size:1.15rem"><strong>Inference for binomial proportions — intervals and tests for one or two proportions, paired data, ratios, counts and prevalence; with their evaluation, Bayesian methods and sample-size planning.</strong></p>
  <p>
    <a href="https://pypi.org/project/binomcikit/"><img alt="PyPI" src="https://img.shields.io/pypi/v/binomcikit?style=flat-square"></a>
    <a href="https://github.com/pranava-ba/binomcikit/actions"><img alt="tests" src="https://img.shields.io/github/actions/workflow/status/pranava-ba/binomcikit/ci.yml?branch=main&amp;style=flat-square&amp;label=tests"></a>
    <a href="https://pranava-babinomcikit-rtd.readthedocs.io/"><img alt="Docs" src="https://img.shields.io/readthedocs/pranava-babinomcikit-rtd?style=flat-square"></a>
    <a href="https://github.com/pranava-ba/binomcikit/blob/main/LICENSE.txt"><img alt="License" src="https://img.shields.io/badge/license-GPL-blue?style=flat-square"></a>
  </p>
</div>
```

`binomcikit` estimates the proportion of successes *p* in a binomial process and — crucially — lets you
**evaluate** how good an interval is. It began as a complete Python port of the R package
[`proportion`](https://github.com/RajeswaranV/proportion) and has grown into a wider toolkit: the exact **Blaker**
interval and 45 further single-proportion methods, two-group and paired comparisons, ratios and non-inferiority,
Poisson and hypergeometric counts, prevalence from imperfect or pooled tests, predictive values, privacy-protected
proportions, and sample-size planning, with a modern access layer on top. Not sure where to start? See
{doc}`method_selection`, which begins with "what is your problem?".

```python
import binomcikit as bk

bk.ci(x=3, n=20)                      # Wilson (Score) 95% interval — the default
bk.ci(x=3, n=20, method="blaker")     # exact, never wider than Clopper–Pearson
bk.compare(x=3, n=20)                  # every method's interval, side by side
bk.plot_coverage(n=20, methods=["wald", "wilson", "blaker"])
```

## Where to go next

::::{grid} 1 2 2 3
:gutter: 3

:::{grid-item-card} {octicon}`rocket` Getting started
:link: getting_started
:link-type: doc
Install and compute your first interval in under a minute.
:::

:::{grid-item-card} {octicon}`mortar-board` Foundations
:link: foundations/index
:link-type: doc
Probability from zero — proportions, trials, and coverage, with no maths.
:::

:::{grid-item-card} {octicon}`list-unordered` Choosing a method
:link: method_selection
:link-type: doc
Which tool fits your problem, and which of the intervals to use.
:::

:::{grid-item-card} {octicon}`beaker` Methods
:link: methods/index
:link-type: doc
One page per interval or problem — *Use it* and *Understand it*.
:::

:::{grid-item-card} {octicon}`checklist` Tutorials
:link: tutorials/index
:link-type: doc
Worked scenarios: A/B tests, quality control, zero events, choosing a method, sizing an LLM eval.
:::

:::{grid-item-card} {octicon}`sync` The Bayesian toolbox
:link: bayesian_toolbox
:link-type: doc
Credible intervals, Bayes factors, empirical Bayes, prediction.
:::

:::{grid-item-card} {octicon}`git-compare` binomcikit vs the rest
:link: comparison
:link-type: doc
How it compares to scipy, statsmodels and R — same numbers, plus an evaluation layer.
:::

:::{grid-item-card} {octicon}`question` FAQ & troubleshooting
:link: faq
:link-type: doc
Why is my interval `[0, 0]`? What does ZWI mean? Answers to the common snags.
:::

:::{grid-item-card} {octicon}`code` API reference
:link: api/index
:link-type: doc
Every public function, with parameters and returns.
:::

::::

## Why binomcikit?

- **Comprehensive** — thirteen original interval methods plus 45 extended ones, and tools for two groups, paired data, ratios, counts, prevalence, predictive values, pooled tests and private releases.
- **Evaluation built in** — not just "compute an interval" but "how well does it cover, how wide is it, where does it fail?"
- **Validated** — checked against `statsmodels` and published tables where they exist, plus golden-value and property tests. Where a published number could *not* be reproduced, the method's page says so.
- **Modern & familiar** — pandas `DataFrame` outputs, interactive Plotly figures, and a `from_data` / `compare` / `recommend` access layer the R original lacks.

```{toctree}
:hidden:
:caption: Start here

getting_started
preview
foundations/index
```

```{toctree}
:hidden:
:caption: Guides

method_selection
evaluating_intervals
bayesian_toolbox
access_layer
planning
benchmarks
use_cases_by_industry
comparison
faq
gallery
```

```{toctree}
:hidden:
:caption: Tutorials

tutorials/index
```

```{toctree}
:hidden:
:caption: Methods

methods/index
```

```{toctree}
:hidden:
:caption: The maths

theory/index
```

```{toctree}
:hidden:
:caption: Reference

api/index
glossary
migrating_from_r
versioning
under_the_hood
```
