# Structural properties of the intervals

A confidence interval for a proportion *should* be inside [0, 1], have lower ≤ upper, contain the sample proportion, grow with the number of
successes x, and be wider at higher confidence. Most methods satisfy all of these; some do not, and it is better to know before you rely on one.
This page is measured, not asserted: `tools/gen_method_properties.py` checks every deterministic method for all x = 0…n at n = 1, 2, 3, 5, 10, 25, 60 and
α = 0.01, 0.05, 0.1, 0.2, and `tests/test_method_properties.py` fails if any row changes.

**37 of 52 methods satisfy every property** (finite and inside [0, 1]; lower ≤ upper; monotone in x; contain x/n; nested in α). The table lists the
exceptions only in the "fails" column; "none" means all six hold on the whole grid.

| `method=` | Method | Coverage | Fails on the grid |
|---|---|---|---|
| `wald` | Wald | approximate | none |
| `wilson` | Wilson | approximate | none |
| `agresti-coull` | Agresti–Coull | approximate | none |
| `arcsine` | ArcSine | approximate | can exclude x/n, not monotone in x, not nested in alpha |
| `logit` | Logit-Wald | approximate | not monotone in x |
| `waldt` | Wald-T | approximate | not monotone in x |
| `lr` | Likelihood ratio | approximate | none |
| `exact` | Clopper–Pearson | guaranteed | none |
| `midp` | Mid-P | approximate (mid-p) | none |
| `jeffreys` | Jeffreys | approximate | can exclude x/n |
| `blaker` | Blaker | guaranteed | none |
| `pratt` | Pratt | approximate | none |
| `mean-pratt` | Mean Pratt | approximate | none |
| `andersson-nerman` | Andersson-Nerman | approximate | none |
| `guan` | Guan generalised score (a=0.3) | approximate | none |
| `wald-bs` | Blyth-Still Wald | approximate | none |
| `wilson-tuned` | Tuned Wilson | approximate | none |
| `agresti-coull-tuned` | Tuned Agresti-Coull | approximate | none |
| `logit-tuned` | Tuned logit | approximate | not monotone in x |
| `clopper-pearson-tuned` | Tuned Clopper-Pearson | approximate | none |
| `cloglog` | Complementary log-log | approximate | not monotone in x |
| `arcsine-shifted` | Arcsine, 3/8-shifted centre | approximate | none |
| `probit` | Probit | approximate | none |
| `modified-wilson` | Modified Wilson | approximate | none |
| `modified-jeffreys` | Modified Jeffreys | approximate | none |
| `poisson` | Garwood (Poisson) | approximate | none |
| `freeman-tukey` | Freeman-Tukey | approximate | none |
| `soc` | Second-order corrected | approximate | not monotone in x, not nested in alpha |
| `hoeffding` | Hoeffding | exact | none |
| `chernoff` | Chernoff-KL | exact | none |
| `bernstein` | Bernstein | exact | none |
| `empirical-bernstein` | Empirical Bernstein | exact | none; needs n ≥ 2 (raises at n = 1) |
| `cressie-read` | Cressie-Read (lam=2/3) | approximate | none |
| `lr-star` | Higher-order LR (r*) | approximate | none |
| `sterne` | Sterne | exact | none |
| `bsc` | Blyth-Still-Casella | exact | none |
| `admissible` | Admissible exact (refined Clopper-Pearson) | exact | none |
| `lco` | Length/Coverage Optimal (Schilling-Doi) | exact | none |
| `olc` | Optimal locally correct | local | none |
| `coverage-adjusted` | Coverage-adjusted CP (Thulin) | approximate | none |
| `score-cc` | Score + continuity (Newcombe) | approximate | none |
| `wald-i` | Wald-I (exact boundary rows) | approximate | not monotone in x |
| `wald-i-cc` | Wald-I + continuity | approximate | not monotone in x |
| `wald-recentred` | Recentred Wald-I | approximate | can exclude x/n, not monotone in x, not nested in alpha |
| `wald-recentred-cc` | Recentred Wald-I + continuity | approximate | not monotone in x, not nested in alpha |
| `analytic-percentile` | Analytic percentile bootstrap | approximate | not monotone in x |
| `analytic-percentile-cc` | Analytic percentile bootstrap + cc | approximate | not monotone in x |
| `analytic-bcp` | Analytic bias-corrected percentile | approximate | not monotone in x |
| `analytic-bcp-cc` | Analytic bias-corrected percentile + cc | approximate | none |
| `arcsine-anscombe` | Arcsine-cc-Anscombe | approximate | not monotone in x, not nested in alpha |
| `mixture` | Mixture CS (Beta(1/2,1/2)) | anytime | none |
| `normal-mixture` | Normal-mixture CS | anytime | none |

## What the failures mean

- **Not monotone in x.** The upper (or lower) limit for x + 1 successes is below the one for x. It happens with the transformed-scale and Wald-type
  intervals when x is tiny or close to n (the variance estimate changes faster than the centre). It is a property of the *formula*, not a bug, and it is why the
  guaranteed-coverage methods (Clopper–Pearson, Blaker, Sterne, …) are preferred for regulatory work.
- **Can exclude x/n.** Typically at x = 0 or x = n. Jeffreys' equal-tailed interval has a positive lower limit at x = 0 (use `modified-jeffreys` for the
  boundary-corrected version); the ArcSine interval collapses to a point that excludes the estimate there.
- **Not nested in α.** The 99% interval is not always a superset of the 95% interval. This is a symptom of the same formula-level irregularities
  (clamping at 0 or 1, boundary rules) and is only seen at very small n.
- **Needs n ≥ 2.** `empirical-bernstein` estimates a variance from the data and cannot with a single trial.

Methods with a guarantee (`guarantee` column of {func}`binomcikit.list_methods`) are *about coverage*, which is a different property from the structural ones above:
a guaranteed-coverage interval can still fail to be monotone in x (none of the ones above do on this grid, but Sterne-type constructions can in principle).
