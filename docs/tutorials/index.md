# Tutorials & cookbook

The rest of the docs explain *what* each method is. These pages show you *doing the job* — real
scenarios, worked start to finish, with the reasoning about which method to reach for and how to report
the answer. Every number is computed live when the docs are built, so you can copy a tutorial and run it
on your own counts.

:::{note}
New to the ideas? The {doc}`Foundations <../foundations/index>` course and the {doc}`method-selection
guide <../method_selection>` are the background these tutorials assume. Each tutorial links back to the
concepts it uses.
:::

## Worked tutorials

1. **{doc}`A/B test: comparing two conversion rates <ab_test>`** — estimate each arm honestly, then build
   the interval for the *difference* with `bk.diff_interval` and see why overlapping intervals are only a rough look.
2. **{doc}`Quality control: is the defect rate below 1%? <quality_control>`** — turn a pass/fail
   question into a posterior probability, and see why a confidence interval and a decision are not the
   same thing.
3. **{doc}`Zero events in n trials: the rule of three <zero_events>`** — what to report when *nothing*
   happened, why Wald gives the useless `[0, 0]`, and where "3/n" comes from.
4. **{doc}`Choosing a method for your own data <choosing_a_method>`** — let `compare` and `recommend` do
   the measuring, and learn to read their tables.
5. **{doc}`Sizing and comparing an LLM eval benchmark <llm_eval_benchmark>`** — a 5-point gap on 100
   questions looks real; `bk.power` shows you have roughly a 1-in-5 chance of having caught it at all.

## Other problems

The tutorials above use a single proportion or two groups. For other problems the method guides have worked
examples: {doc}`paired data <../methods/paired>` (comparing two models on the same questions),
{doc}`ratios and non-inferiority <../methods/ratio_noninferiority>`, {doc}`counts <../methods/poisson_hypergeometric>`,
{doc}`prevalence from an imperfect test <../methods/seroprevalence>`, {doc}`PPV and NPV <../methods/predictive_values>`,
{doc}`pooled testing <../methods/pooled_testing>` and {doc}`private releases <../methods/differential_privacy>`.
The {doc}`method-selection guide <../method_selection>` starts from "what is your problem?".

6. **{doc}`Two models, one test set <paired_models>`** — the same 78 versus 83 on the *same* 100 questions, where the overlap of the
   models' errors, not the two scores, decides how strong the evidence is.

## Cookbook

**{doc}`Copy-paste recipes <cookbook>`** — one-liners for the common tasks: an interval from counts or
from raw data, a posterior probability, a coverage curve, the point estimate, and more.

```{toctree}
:hidden:
:maxdepth: 1

ab_test
quality_control
zero_events
choosing_a_method
llm_eval_benchmark
paired_models
cookbook
```
