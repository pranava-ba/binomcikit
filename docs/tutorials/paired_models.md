---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Two models, one test set: is B really better than A?

**The situation.** You ran Model A and Model B on the *same* 100 questions. A passed 78, B passed 83. The
{doc}`LLM-benchmark tutorial <llm_eval_benchmark>` compared the two scores as if they came from two separate groups
of questions. They did not: every question was asked of both models. That makes the data **paired**, and the right analysis
uses it.

**The question.** Does the 5-point gap mean B is better, and how much does it matter *which* questions each model got wrong?

## The data are a 2 × 2 table

For each question record whether A passed and whether B passed:

| | B passes | B fails |
|---|---|---|
| **A passes** | $n_{11}$ | $n_{12}$ |
| **A fails** | $n_{21}$ | $n_{22}$ |

The two scores, 78 and 83, only fix the *margins* of this table. The cells depend on how the two models' errors overlap, and
that changes the answer. Only the **discordant** questions ($n_{12}$, where A passed and B failed, and $n_{21}$, the reverse)
carry information about a difference. Questions both models pass or both fail say nothing about which is better.

```{code-cell} python
import binomcikit as bk

# from raw per-question results (1 = passed); here a tiny example
print(bk.paired_table([1, 1, 0, 0, 1], [1, 0, 0, 1, 1]))   # (n11, n12, n21, n22)
```

## Three ways to get 78 versus 83

All three tables below have the same margins (A passes 78, B passes 83), so an analysis that looks only at the two scores cannot
tell them apart.

```{code-cell} python
tables = {
    "models fail on the same questions": (77, 1, 6, 16),
    "moderate overlap": (72, 6, 11, 11),
    "errors almost unrelated": (65, 13, 18, 4),
}
for name, (n11, n12, n21, n22) in tables.items():
    assert n11 + n12 == 78 and n11 + n21 == 83 and n11 + n12 + n21 + n22 == 100
    p = bk.paired_test(n11, n12, n21, n22, "mid-p").p_value
    lo, hi = bk.paired_diff_interval(n11, n12, n21, n22, 0.05, "score")
    print(f"{name:36s} discordant {n12 + n21:2d}   mid-p {p:.3f}   A - B in [{lo:+.3f}, {hi:+.3f}]")
```

When the models fail on mostly the same questions (the first table), only 7 questions separate them and 6 of those favour B, which
is as strong as this gap gets: the interval for A − B nearly excludes zero. When their errors are almost unrelated (the last
table), 31 questions separate them, 18 for B and 13 for A, and 5 net points are easily noise. The scores are identical; the
evidence is not.

## What to run

`bk.paired_test` gives a p-value for "the two models pass equally often". The default `"mid-p"` is the pragmatic choice; `"exact"` is the
conservative conditional test and `"mcnemar"` the classic large-sample one. `bk.paired_tests` runs all of them so you can see whether the
conclusion depends on the choice (see {doc}`../methods/paired` for what each one is).

```{code-cell} python
tab = tables["moderate overlap"]
bk.paired_tests(*tab).round(4)
```

For the size of the gap, use the interval for the difference $p_{12}-p_{21}$ (A's pass rate minus B's), which is
inverted from the score test and so agrees with McNemar:

```{code-cell} python
print("A - B, score:", tuple(round(v, 3) for v in bk.paired_diff_interval(*tab, 0.05, "score")))
print("A - B, Wald :", tuple(round(v, 3) for v in bk.paired_diff_interval(*tab, 0.05, "wald")))
print("odds of 'A only' to 'B only', exact:", tuple(round(v, 2) for v in bk.paired_odds_interval(tab[1], tab[2])))
```

## Why this beats comparing two intervals

Compare it with what the unpaired analysis of the {doc}`previous tutorial <llm_eval_benchmark>` gives for the same scores:

```{code-cell} python
lo, hi = bk.diff_interval(83, 100, 78, 100)
print(f"unpaired, B - A: [{lo:+.3f}, {hi:+.3f}]  (width {hi - lo:.3f})")
for name, t in tables.items():
    lo, hi = bk.paired_diff_interval(*t, 0.05, "score")
    print(f"paired, {name:34s} width {hi - lo:.3f}")
```

The unpaired interval always has the same width because it only sees the two scores. The paired interval is narrower when the models'
errors overlap, and about as wide as the unpaired one when they do not. (If the models' errors were negatively correlated, so that one tends to
succeed where the other fails, the paired interval would be *wider* than the unpaired one, and correctly so.)

## How to report it

> Model B passed 83/100 questions and Model A 78/100 on the same set. They disagreed on 17 questions (11 favouring B, 6 favouring A).
> The difference in pass rate (A − B) was −5.0 points (95% score interval −13.7 to +3.4; mid-P p = 0.24). The data do not establish that
> B is better.

Always state the **number of discordant questions** and how they split. It is the number that determines the strength of the evidence.

## Pitfalls

- **Do not use two Wilson intervals, or a two-sample test, on paired data.** Overlap of the two intervals says nothing about the pairing.
- **Report the test you pre-specified.** Running all 19 tests and picking the smallest p-value inflates the error rate; `paired_tests` is for
  checking robustness, not for shopping.
- **Pairing needs the same questions in the same set.** If the two models saw different samples, use {doc}`ab_test` instead.
- **Many questions that look different are not independent.** If the benchmark has clusters (many variants of one problem), the questions are not independent
  trials and every interval here is too narrow.
- **Planning.** The sample size that detects a gap depends on the discordant rate, not just the gap. If a pilot shows few disagreements, you need far fewer
  questions than the unpaired calculation in {doc}`llm_eval_benchmark` suggests.

## See also

{doc}`../methods/paired` (all 19 tests and the intervals, with their derivations and checks), {doc}`llm_eval_benchmark` (the unpaired view), {doc}`ab_test`.
