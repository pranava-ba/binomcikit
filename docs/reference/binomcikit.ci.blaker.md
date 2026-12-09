# `ci.blaker`

```{eval-rst}
.. module:: binomcikit.ci.blaker
```

**Blaker's exact confidence interval** — **new in binomcikit, with no counterpart in the R
`proportion` package.** An exact interval whose {term}`coverage` is guaranteed ≥ 1 − α and that is
provably {term}`nested <nested interval>` inside {term}`Clopper–Pearson` (never wider), so it dominates
it. See the narrative page {doc}`../methods/blaker` for the full story and derivation.

```{contents} Functions in this module
:local:
:depth: 1
```

---

## `ciblaker`

```{eval-rst}
.. autofunction:: binomcikit.ci.blaker.ciblaker
```

**In plain words** — For every possible count `x`, returns the interval of proportions θ for which the
observed `x` is not "too extreme", judged by Blaker's two-sided {term}`acceptability function`
γ(x, θ). Keeps every θ with γ ≥ α.

**The maths** — With `g(x, θ) = min(P(X ≤ x), P(X ≥ x))` and
`γ(x, θ) = P_θ(g(X, θ) ≤ g(x, θ))`, the interval is `{ θ : γ(x, θ) ≥ α }`, whose ends solve
`γ(x, θ) = α` (found by root-finding inward from the Clopper–Pearson bounds).

## `ciblakerx`

```{eval-rst}
.. autofunction:: binomcikit.ci.blaker.ciblakerx
```

**In plain words** — The same interval for a single observed `x`.

**Verification** — Because no reference implementation is bundled, correctness is checked against
Blaker's two defining theorems — nesting inside Clopper–Pearson and coverage ≥ 1 − α on a θ grid —
plus frozen golden limits (`tests/test_blaker.py`).

{doc}`← Back to the R → Python mapping table </r_to_python_mapping>`
