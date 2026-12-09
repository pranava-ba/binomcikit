# `access`

```{eval-rst}
.. module:: binomcikit.access
```

The **access / usability layer** — **new in binomcikit, with no counterpart in the R `proportion`
package.** Conveniences for getting data in, pulling out estimates and curves, and comparing methods.
None add new statistics. See the narrative page {doc}`../access_layer` for worked examples.

```{contents} Functions in this module
:local:
:depth: 1
```

---

## Data input

```{eval-rst}
.. autofunction:: binomcikit.access.from_counts
.. autofunction:: binomcikit.access.from_data
```

## Point estimates & posteriors

```{eval-rst}
.. autofunction:: binomcikit.access.point_estimate
.. autofunction:: binomcikit.access.posterior
.. autofunction:: binomcikit.access.prior
```

## Curve accessors

```{eval-rst}
.. autofunction:: binomcikit.access.coverage_curve
.. autofunction:: binomcikit.access.length_curve
```

## Comparison & recommendation

```{eval-rst}
.. autofunction:: binomcikit.access.compare
.. autofunction:: binomcikit.access.recommend
```

{doc}`← Back to the R → Python mapping table </r_to_python_mapping>`
