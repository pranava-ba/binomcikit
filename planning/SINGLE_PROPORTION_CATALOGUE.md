# Single binomial proportion: the complete catalogue and the completion plan

> Written 2026-10-04. Purpose: one list of **every** method for inference on one binomial proportion that we know of,
> with its status in `binomcikit`, so we can finish the single-proportion core before widening further.
> It extends `MISSING_METHODS.md` (which covers what was added in the port) and `PAPER_LIBRARY.md` (the papers read).

**How reliable is this list?** It is built from (a) what the package implements, checked against `bk.list_methods()` and the original
13 methods; (b) `MISSING_METHODS.md` and `PAPER_LIBRARY.md`, which were built from the papers and software; and (c) **my own knowledge of the
literature, marked "memory"** in the Source column. Items marked *memory* have **not** been checked against a primary text and must go through
the `binomcikit-primary-source-check` step before any code is written. "Exhaustive" is a claim nobody can prove: the way to make it true is
a systematic literature search (see Section 12), not this list.

Status: ✅ implemented and verified · ◐ implemented with a caveat · ❌ not implemented · ⛔ deliberately not implemented (reason given).

## 1. Normal-approximation (Wald-type) intervals

| Method | Source | Status |
|---|---|---|
| Wald, Wald + continuity correction, Wald adjusted (add pseudo-counts) | classical | ✅ original port |
| Agresti–Coull, add-4 (z = 2), adjusted-Wald | Agresti & Coull 1998 | ✅ |
| Wald-I, Wald-I + cc | Vollset 1993; Pires & Amado 2008 | ✅ `wald-i`, `wald-i-cc` |
| Recentred Wald, + cc | Brown, Cai & DasGupta 2002; Pires & Amado | ✅ `wald-recentred`, `-cc` |
| Blyth–Still Wald (WBS) | Blyth & Still 1983; Vollset 1993 | ✅ `wald-bs` |
| Wald-T (Student-t) | R `proportion` | ✅ |
| Andersson–Nerman covariance-corrected Wald | Andersson 2024 | ✅ `andersson-nerman` |

## 2. Score (Wilson) family

| Method | Source | Status |
|---|---|---|
| Wilson score, + cc (Newcombe 4), adjusted | Wilson 1927; Newcombe 1998 | ✅ `wilson`, `score-cc` |
| Modified Wilson (boundary rules) | Brown, Cai & DasGupta 2001 | ✅ `modified-wilson` |
| Guan generalised score (`a = 0.3`; `a = 1/4` is Wilson) | Guan 2012 | ✅ `guan` |
| Level-tuned Wilson (ACD, L2) | Konietschke & Brunner 2026; Reiczigel 2003 | ✅ `wilson-tuned` |
| Cressie–Read power-divergence (`lam = 1` Wilson, `lam = 0` LR) | Cressie & Read 1984 | ✅ `cressie-read` |
| Uniform-noise and split Wilson (randomised) | Decrouez & Hall 2014; Thulin 2014 | ◐ randomised |
| **Skewness-corrected score (one-sample SCAS)** | Laud & Dane 2014; Gart & Nam 1988 (the two-sample/ratio form is implemented in `predictive.py`; the one-sample form is **not**) | ❌ candidate, high value |
| Score with Edgeworth/Bartlett correction | memory (Cai 2005 is the one-sided `soc`) | ◐ `soc` only |

## 3. Transformed-scale intervals

| Method | Source | Status |
|---|---|---|
| Arcsine (variance-stabilising), + Anscombe shift, + cc | Anscombe 1948; Pires & Amado XVII | ✅ |
| Logit-Wald, adjusted; Haldane–Anscombe | | ✅ |
| Probit, complementary log-log | R `binom` | ✅ |
| Freeman–Tukey double arcsine | Freeman & Tukey 1950 | ◐ numerical inversion |
| Cube-root (Paulson–Camp / Pratt) | Pratt 1968 | ✅ `pratt`, `mean-pratt` |

## 4. Likelihood-based

| Method | Source | Status |
|---|---|---|
| Likelihood ratio (profile), adjusted, cc | | ✅ |
| Higher-order r* | Barndorff-Nielsen 1986 | ✅ `lr-star` |
| **Bartlett-corrected LR** | memory | ❌ candidate, low priority |
| **Relative-likelihood (support) intervals, e.g. 1/8, 1/32** | memory (Royall) | ❌ candidate, low priority |
| Poisson-approximation (Garwood) | Garwood 1936 | ✅ `poisson` |

## 5. Exact and optimal-exact (coverage ≥ 1 − α)

| Method | Source | Status |
|---|---|---|
| Clopper–Pearson; mid-P | 1934 | ✅ |
| Blaker | Blaker 2000 | ✅ (new in this port) |
| Sterne (minlike) | Sterne 1954; Dümbgen 2021 | ✅ |
| Blyth–Still–Casella | Blyth & Still 1983; Casella 1986 | ✅ `bsc` (exact, **not** length-minimal in 14 of 180 cases) |
| Length/coverage optimal (LCO), mean-adjusted | Schilling & Doi 2014 | ✅ `lco` |
| Wang's admissible (refined Clopper–Pearson) | Wang 2014; Wang, Yu & Zhang 2025 | ✅ `admissible` |
| Optimal locally correct (OLC) | Garthwaite et al. 2024 | ✅ `olc` |
| Level-tuned Clopper–Pearson | Konietschke & Brunner 2026 | ✅ `clopper-pearson-tuned` |
| **Crow (1956); Clunies-Ross (1958)** | memory; Schilling & Doi show Crow fails (n = 20, x = 9, 10, 11) | ❌ not implemented (their construction is the Sterne/BSC family; Crow's failure case is not tested) |
| **Fuzzy / randomised-exact intervals (Geyer & Meeden 2005)** | memory | ❌ candidate |
| Zieliński 2022 randomised Clopper–Pearson | | ⛔ exact only on average over θ (true coverage ≈ 0.93) |
| Blyth (1986) approximate-optimal | memory | ❌ not looked at |

## 6. Bayesian

| Method | Source | Status |
|---|---|---|
| Beta-prior posterior equal-tail and HPD intervals (any `a`, `b`: uniform, Jeffreys, Haldane, Perks, Kerman) | | ✅ original port |
| Bayes factors (6 hypotheses tests), probability of positive/negative, posterior predictive, empirical Bayes | | ✅ |
| Modified Jeffreys (boundary rules) | Brown, Cai & DasGupta 2001 | ✅ |
| **Bayesian assurance criteria (ACC / ALC / WOC)** | Joseph, Wolfson & du Berger 1995 | ◐ `sample_size_bayes`, `sample_size_assurance` exist; the three-criterion set was not audited |
| **Generalised fiducial / confidence distributions** | memory (Hannig) | ❌ candidate, low priority |

## 7. Concentration-inequality (non-asymptotic) intervals

| Method | Source | Status |
|---|---|---|
| Hoeffding, Chernoff–KL, Bernstein, empirical Bernstein | 1963; 1952; 1924; Maurer & Pontil 2009 | ✅ (empirical Bernstein ◐: very conservative) |
| **Bennett; Bentkus; Pinelis; Anderson–Samuels** | memory | ❌ candidate, low value (all dominated by exact methods for a binomial) |

## 8. Sequential and anytime-valid

| Method | Source | Status |
|---|---|---|
| Beta-binomial mixture, normal mixture, hedged-capital betting | Robbins 1970; Howard et al. 2021; Waudby-Smith & Ramdas 2024 | ✅ |
| Predictable-plug-in empirical Bernstein (`preb`), closed-form EB (`ceb`, `ceb-exact`) | WSR 2024; Chugg & Ramdas 2025 | ✅ |
| **Stitched boundaries, sequential Wilson, e-value intervals** | memory (Howard et al. 2021) | ❌ candidate |

## 9. Bootstrap and resampling

| Method | Source | Status |
|---|---|---|
| Smooth, percentile, BCa; analytic percentile and bias-corrected percentile (+cc) | Wang & Hutson 2013; Pires & Amado 2008 | ✅ |
| Parametric bootstrap-t, studentised bootstrap | memory | ❌ low value (the binomial bootstrap law is exactly Binomial(n, x/n); see the analytic versions) |

## 10. Point estimators, p-values, one-sided bounds

| Item | Status |
|---|---|
| MLE, Agresti–Coull centre, Jeffreys mean, Laplace mean, median-unbiased | ✅ `bk.point_estimate` |
| **Minimax estimator (x + √n/2)/(n + √n) (Hodges–Lehmann)**; shrinkage variants | ❌ trivial to add; memory |
| Exact two-sided p-values: minlike, central (doubling), Blaker; mid-P; score and Wald z; LR | ✅ `bk.pvalue`, `bk.reject` |
| One-sided exact bounds (Clopper–Pearson upper bound; rule of three; success-run reliability) | ◐ rule of three and zero-failure bounds in `planning`; no general `alternative="less"/"greater"` argument on `bk.ci` |
| Equivalence and non-inferiority for a single proportion (TOST) | ✅ `bk.equivalence_test`, `bk.power_equivalence` |

## 11. Planning and prediction

| Item | Status |
|---|---|
| Sample size: plug-in, worst case, Okamoto, relative margin, stable-width, Bayesian, assurance, equivalence, upper bound, dropout inflation | ✅ |
| **Wilson-based sample size with assurance (Liu 2025)** | ❌ paper not obtained |
| Posterior predictive for future successes (Bayesian) | ✅ `probpre`, `probprex` |
| **Frequentist prediction intervals for a future count** (Nelson 1982; Hahn & Meeker; Thatcher 1964) | ❌ candidate, medium value |

## 12. Situations a single proportion often needs and we lack

These are not new interval formulae; they are *departures from the iid binomial assumption*, and each is a real gap.

| Situation | Why it matters | Status |
|---|---|---|
| **Clustered or correlated trials** (design effect, Rao–Scott, effective sample size; beta-binomial / quasi-binomial) | LLM evals with question families; clinical clusters; the intervals in this package are too narrow if trials cluster | ❌ **highest-value gap** |
| **Survey weights and complex designs** (Kish effective n; Korn–Graubard exact intervals) | official statistics | ❌ candidate |
| **Finite-population correction** for sampling without replacement | audits | ◐ hypergeometric for counts; no FPC for Wilson/Wald |
| **Missing data** (multiple-imputation Wilson, Lott & Reiter 2020) | | ❌ candidate |
| **Misclassification** (imperfect test) | | ✅ `seroprevalence` (needs sensitivity and specificity samples) |
| **Meta-analysis of proportions** (logit / Freeman–Tukey / GLMM random effects) | pooling many single proportions | ❌ out of scope for now |

## Summary

- **Implemented:** the 13 original methods plus 45 registry methods, bootstrap variants, Bayesian toolkit, evaluation (coverage, length, p-confidence, error), planning and p-values.
  Nearly all *named* interval formulae in the standard reviews (Vollset 1993, Newcombe 1998, Brown–Cai–DasGupta 2001, Pires & Amado 2008) are in.
- **Genuine gaps in single-proportion formulae:** one-sample skewness-corrected score (SCAS), Crow/Clunies-Ross, fuzzy intervals, Bartlett LR, support intervals,
  minimax estimator, frequentist prediction intervals, one-sided `alternative=` on `bk.ci`, more concentration bounds, stitched/e-value sequential bounds.
  Most of these are low value: the single-proportion *interval* problem is close to saturated.
- **Genuine gaps in the problem statement (Section 12):** clustering, survey weights, finite-population correction and missing data. These matter more than any
  further interval formula, because they change when the existing intervals are *wrong*.

## Completion plan (single-proportion core)

1. **Verify the catalogue.** Run a systematic literature search (Crossref / OpenAlex / Semantic Scholar, using `paper-explorer/scripts/recent_scan.py`) for
   "binomial proportion confidence interval" 1990–2026 and diff the titles against Sections 1–11. Anything not in the list gets a row. *Needs: nothing from you; the scan needs network.*
2. **Close the cheap gaps (hours each):** one-sided `alternative=` on `bk.ci`/`bk.interval`; minimax estimator; one-sample SCAS (Laud & Dane; verify against the `ratesci` R source as done for the ratio case);
   frequentist prediction interval; Bartlett LR and support intervals (documentation-grade).
3. **Close the structural gap:** clustered/correlated trials and finite-population correction, as one `binomcikit.clustered` module with a documented effective-sample-size route
   (Wilson/Clopper–Pearson on `n_eff`, Rao–Scott) and a beta-binomial interval. This is where the largest practical gain is.
4. **Cross-validate against R** (`ExactCIone`, `binom`, `exactci`, `PropCIs`, `ratesci`) once on a machine with R, to turn "reproduced from the paper" into "agrees with the reference implementation" for the exact intervals. *Needs: an R installation or the outputs.*
5. **Freeze the single-proportion API** (one consistent `bk.interval(x, n, method=, alternative=, alpha=)`) before widening.
