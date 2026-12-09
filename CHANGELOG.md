# Changelog

All notable changes to **binomcikit** are recorded here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/); versions follow SemVer.

## [6.0.0] — release candidate (not yet published)
**Scope of this release.** 6.0.0 is the first release under the policy in `docs/versioning.md`. The stability promise covers **inference for a single binomial
proportion**. Everything added since 3.0.8 for other problems is **preview** (see `docs/preview.md`): `diff_interval` and the other two-sample functions, the paired,
ratio / non-inferiority / Mantel-Haenszel, Poisson, hypergeometric, seroprevalence, PPV/NPV, pooled-testing and differential-privacy functions. Preview functions work
as documented but emit a `PreviewWarning` once per function, carry a preview note in their docstring, and may change in a minor release. The version skips 4.x and 5.x on purpose.
### Fixed — release checks (2026-12-08)
- `method="admissible"` could return a non-admissible (needlessly wide) interval with SciPy 1.18: the upper-limit search re-tested a point lying exactly on the
  tolerance, so rounding decided the result (n = 30, alpha = 0.05: total length 8.7806 instead of 8.7726). Coverage was never below nominal.
- 16 hand-written API reference pages were excluded by the `reference/` rule in `.gitignore` and never reached the published docs.
- CI: the mypy job installs `[plots]`; the benchmark gate times the reference commit on the same runner.

### Fixed — input handling (2026-10-04)
- **numpy and pandas counts were rejected.** `bk.ci(np.int64(3), np.int64(20))`, `bk.ciwd(np.int64(20), 0.05)` and `bk.covpwd(..., a=np.int64(1), ...)` raised
  `ValueError` because the validators tested `isinstance(x, (int, float))`. They now accept any real number type, so `df["ok"].sum()` works.
- **Whole-number floats and small dtypes.** Count-like arguments (`n`, `x`, `h`, `B`, and the two-sample and paired counts) given as numpy scalars or whole-number floats are converted to plain `int`
  at every public entry point. Before, the dtype of the output column followed the input type, and an unsigned or small integer could overflow in the interval arithmetic (`np.uint8(255) + 1`).
- `h` is accepted as a whole number everywhere (`cialr(20, 0.05, 2.0)` raised while `ciawd(20, 0.05, 2.0)` did not); 2.5 is still rejected.
- **A NaN `alpha` was accepted** by every interval function (the range test `alpha > 1 or alpha < 0` is false for NaN) and produced a table of NaN limits; it now raises `ValueError`.
- Tests: `tests/test_input_types.py`.
### Added — release hardening (2026-10-04)
- **Independent oracle for the evaluation families** (`tests/test_metric_engine_oracle.py`, 83 tests): every `covp*`, `length*`, `err*` and `pcopbi*` function (19 interval variants each) is compared with a brute-force
  implementation written from the definition and fed the limits of the matching `ci*` function. Verifies the wiring of the adjusted, continuity-corrected and Bayesian variants, which the older tests only checked for plausibility. No discrepancy was found.
- `binomcikit.PREVIEW`, `PreviewWarning`, `is_preview()`; `BINOMCIKIT_PREVIEW_WARNINGS=0` silences the warning. Docs: `docs/preview.md`; `docs/versioning.md` is now in force.
- `docs/methods/properties.md` and `tests/test_method_properties.py`: six structural properties (finite, in range, ordered, monotone in x, contains x/n, nested in alpha) measured for
  every deterministic method on n = 1..60 and alpha = 0.01..0.2 and pinned; 37 of 52 satisfy all six, and the exceptions are documented, not bugs. `tools/gen_method_properties.py` regenerates the table.
- `tools/gen_reference_pages.py` now writes an orphan index (the old one made incremental `-W` docs builds fail with "document isn't included in any toctree").
- Classifiers: Python 3.13, "Production/Stable"; project description updated.
## Unreleased material that is now part of 6.0.0 (see the entries below)
### Added — proportions under differential privacy (2026-10-04)
- New module `binomcikit.dp`: `dp_interval(released, n, alpha, method, mechanism, epsilon, sigma2)` with `"bayes-jeffreys"`, `"bayes-uniform"`, `"exact"`, `"wald-dp"`, `"wilson-dp"` for the Laplace and (Bayesian, exact) discrete Gaussian
  mechanisms, and `dp_release` for simulation (Kao & Reiter 2025, arXiv:2511.02227 v3). Deterministic: the posterior is computed by quadrature (not Gibbs) and the exact interval by closed-form tail probabilities (not simulation).
  The paper has no tabulated values; tests use limiting cases (no noise: Beta quantiles; exact -> mid-P to 1e-9; discrete Gaussian -> Clopper-Pearson), the tail-crossing equations, and simulated coverage (exact >= 95%, Bayes near nominal).
  The paper's eqs. (17)-(18) have min/max swapped; the Clopper-Pearson logic is implemented. Not implemented: clipped-release (truncated noise) variants; Hall et al. 2026 was not found. Guide: `docs/methods/differential_privacy.md`.
### Added — pooled (group) testing (2026-10-04)
- New module `binomcikit.pooled`: `pooled_estimate(x, n, m, method)` (`"mle"`, `"firth"`, `"burrows"`, `"gart"`; unequal pool sizes allowed) and `pooled_interval(..., method)` (`"exact"` for one pool size, `"lr"`, `"score"`, `"wald"`),
  after Hepworth & Biggerstaff (2017, JABES 22, 602-614). Reproduced by exact enumeration: Brookmeyer's MLE 0.00844 and relative biases 243% / 0.43% / -1.81%, the three psi values (0.211, 0.183, 0.0105), Firth +0.17% and Gart -2.39%
  at psi for the 7x100 design, and Gart's -1.46% for the 55 105 255 506 design; Firth equals Burrows for equal pools. The paper's printed score function has a garbled sign in the extracted text; the code uses the derivative of the log-likelihood.
  The intervals are standard constructions tested by their defining equations and exact coverage, not from the paper. No Firth-based interval (the 2026 paper named in the TODO was not found). Guide: `docs/methods/pooled_testing.md`.
### Added — PPV / NPV intervals (2026-10-04)
- New module `binomcikit.predictive`: `predictive_value_interval(x1, n1, x0, n0, prevalence, alpha, method)` with `"gart-nam"` (skewness-corrected score ratio interval), `"fieller"`, `"delta"` and `"mover-j"`, and
  `ratio_interval`. The CIfinder R package's worked example (31/34, 32/44, prevalence 0.07) reproduces to 6 decimals for Gart-Nam, Fieller and delta; the Gart-Nam match needs the skewness term and no N/(N-1)
  variance factor (found by testing the four combinations). MOVER-J is checked for consistency only. Not implemented: bootstrap (the package's example was not reproduced by a plain percentile bootstrap), Walter, Pepe, continuity-corrected Zhou. Guide: `docs/methods/predictive_values.md`.
### Added — closed-form empirical-Bernstein confidence sequence (2026-10-04)
- `bk.cibetseq(..., method="ceb")` (Chugg & Ramdas 2025, arXiv:2512.21300, Theorem 3.3, `kappa` default 0.25) and `method="ceb-exact"` (their Proposition 3.1 mixture, by root finding). The closed form is
  a superset of the exact sequence from its start time t0 (checked), differs from it by < 3e-4 on 0/1 data, the log-integral `I(y; v)` matches numerical quadrature, and anytime coverage is
  <= 5% in 300-stream simulations for both. Not checked against the authors' code or tables (none available offline); validation is by construction and simulation.
### Added — prevalence with an imperfect test (2026-10-04)
- New module `binomcikit.seroprevalence`: `seroprevalence_interval(x, n, alpha, method)` with `"delta"`, `"projection"`, `"score"`, `"phi"` and `"lr"`, plus `prevalence_estimate` and `constrained_mle`
  (DiCiccio, Ritzwoller, Romano & Shaikh 2022). On the Santa Clara data the delta interval [0.003, 0.022] and the score / linear-statistic inversions [0, 0.020] and the projection upper end 0.028 reproduce
  the paper's Tables 1, 2 and 4. Documented non-reproductions: the paper's projection lower end 0.001 does not follow from its Clopper-Pearson box, and the likelihood-ratio upper end is 0.0201 (paper 0.021).
  Not implemented: the bootstrap finite-sample-valid grid interval, the recentred statistic R~n and Cai et al. (2023). Guide: `docs/methods/seroprevalence.md`.
### Added — exact unconditional two-proportion intervals, mean Pratt, primary-source tests (2026-10-04)
- **Exact unconditional intervals for p1 − p2** (`binomcikit.twoprop_exact`; `bk.diff_interval(..., method=)`): `"chan-zhang"` (two one-sided
  score tests), `"agresti-min"` (one two-sided score test) and `"santner-snell"` (tail method on p̂1 − p̂2). Coverage is at least 1 − α for every
  (p1, p2). Reproduces Chan & Zhang (1999) Table 1 (seven examples), Agresti & Min (2001) Table 3 (44 limits), Santner & Snell (1980) Table 3,
  and Fagerland et al. (2011) Table 3. Refuses tables above `max_cells` (default 30 000). Documented disagreements: Agresti & Min's Santner–Snell
  column and Fagerland's Santner–Snell cell are 0.003–0.007 wider than the original paper's tail method (see `docs/methods/two_proportions.md`).
- New registry method `"mean-pratt"` (Vollset 1993): the average of Pratt's limits for neighbouring outcomes, a closed-form stand-in for mid-P;
  reproduces Vollset's Table I.
- New registry method `"andersson-nerman"` (Andersson 2024, eq. 7; aliases `an`, `andersson`): closed-form interval from the covariance-corrected Wald pivot. Its
  coverage is provably at least Wilson's (Theorem 3.1; checked by exact enumeration for n = 10, 25, 60), at the cost of a longer interval. Reproduces the paper's
  expected length 0.3063 (n = 40, p = 0.5; Wilson 0.2926). Needs n > z² to stay inside [0, 1].
- New registry methods `"guan"` (Guan 2012 eq. 8, parameter `a`, default 0.3; `a = 1/4` is Wilson; aliases `generalized-score`) and `"wald-bs"` (Blyth–Still Wald, Vollset's `WBS`, Guan eq. 3).
  `wald-bs` reproduces Vollset's Table I row (n = 10, 100, 1000); `guan` is tested against its own Theorem 1 coverage identity, equals Wilson at `a = 1/4`, and removes Wilson's spike near 0. 
- New registry method `"admissible"` (aliases `refined-cp`, `wang`): Wang's admissible exact interval, the refined Clopper–Pearson (Wang 2014; fast algorithm of Wang, Yu & Zhang 2025).
  Unique, exact (infimum coverage = 1 − α), a subset of Clopper–Pearson at every x. Reproduces Wang's Table 1 (n = 8) and Table 2 (total lengths), the n = 1000 / 1001 middle
  outcomes and the 2 514-death example. Cost ~O(n²): 1 s at n = 100, 45 s at n = 1000. 44 registry methods in all.
- New registry method `"lco"` (alias `schilling-doi`): the Length/Coverage Optimal exact interval (Schilling & Doi 2014), with the transitions between acceptance curves located exactly
  rather than on a 1e-6 grid, and `adjust="mean"` for the paper's mean-coverage-adjusted variant. Reproduces the n = 20 worked example, Table 1 (all rows) and Table 2 (all 15 values),
  the n = 12 coverage comparison and the n = 21 nesting violation. Finding: `"bsc"` is exact but has larger total length than LCO in 14 of 180 cases (n <= 60), by up to 0.014. 45 registry methods in all.
- `bk.diff_interval` gains `"eo"` (Mohammed's elliptically optimal interval; verified against every number of the preprint's Tables 2-3 and its Fig. 9 intervals), `"fiducial"` (Krishnamoorthy et al., infimum coverage 0) and the optimal exact intervals
  `"mp"`, `"mp-improved"`, `"mp-final"` (Cao, Wang & Xie 2025: most probable test + the h-function method; new module `binomcikit.twoprop_optimal`, small samples). Cao et al.'s Tables 4-6 reproduce for the hybrid-score, fiducial,
  Agresti-Min and MP-C0 intervals and for the Agresti-Min and converged hybrid-score improvements; our improvement of the MP interval is 0.9% longer than Table 4 at n = 5 (0.02% at n = 18), documented.
- New module `binomcikit.effects`: `risk_ratio_interval` (Katz, Miettinen-Nurminen score), `odds_ratio_interval` (Woolf, score, conditional exact), `effect_measures`, `noninferiority_test`
  (Farrington-Manning / Miettinen-Nurminen score test of a non-zero difference or non-unit ratio / odds ratio), `equivalence_test` (TOST) and `mantel_haenszel` (CMH test, pooled OR and RR with intervals).
  Reproduces Miettinen & Nurminen's examples 5-6; the score intervals agree with statsmodels to 4 decimals, the exact odds-ratio interval with scipy, Mantel-Haenszel with statsmodels' StratifiedTable.
- New module `binomcikit.paired` for **two paired proportions** (before/after; two tests or two models on the same items): `paired_table`, `paired_test` / `paired_tests` (19 tests from
  Roldan-Nofuentes, Sheth & Vera-Vera 2024: conditional exact, mid-P, the McNemar family incl. Edwards, Bennett-Underwood and three continuity corrections, Wald, modified Wald, likelihood-ratio, Suissa-Shuster
  unconditional exact, Lu's unconditional and revised McNemar and LR tests, Haber, Lui's relative-risk test), `paired_diff_interval` (score, derived and validated by exact coverage; Wald) and
  `paired_odds_interval` (exact conditional). The paper's worked example reproduces for MT, WT, MWT, LRT and RRT (sensitivities and specificities); its printed ODT/ODMT formulas cannot be reconciled with its own
  example, so those tests are not implemented. One printed p-value (MWT, 0.0403) is inconsistent with its statistic (0.0435).
- Exact unconditional difference intervals gain the **Berger-Boos restriction**: `bk.diff_interval(..., method="chan-zhang"|"agresti-min"|"santner-snell", berger_boos=gamma)` searches the nuisance parameter only over the
  range compatible with two Clopper-Pearson (1 - gamma) intervals and reduces each tail's size by gamma (Chan & Zhang 1999 section 4). Reproduces Chan & Zhang's Table 1 for both the
  unrestricted and the gamma = 0.001 columns (28 limits); coverage >= 1 - alpha checked over a (p1, p2) grid.
- New modules `binomcikit.poisson` (`poisson_interval`, `poisson_limits`) and `binomcikit.hypergeom` (`hypergeom_interval/limits` for a finite-population count M, `hypergeom_N_interval/limits` for a
  population size N): Garwood, mid-P, score, Jeffreys, locally correct (LAC; Garthwaite et al. 2026) and Wang's admissible interval for a Poisson mean; Konijn's and Wang's admissible intervals for the hypergeometric.
  Reproduces Garthwaite et al.'s Tables 1-2 (50 limits, 20 average coverages, the length ranking) and Wang et al.'s examples (x = 0, 1, 1000, 1522 earthquakes; the ISO 9001 survey [101837, 113954]; capture-recapture [1293, 2893]).
  Brute force over every integer parameter value confirms exactness and that no limit can be tightened. Not implemented: LAC for the negative binomial and logit examples, hypergeometric LAC (discrete parameter).
- Planning: `sample_size(..., criterion="worst")` / `bk.sample_size_worst` (smallest n whose worst-case width over every x is within the target; Bu & Sun 2024, all five Table II
  sizes reproduce), `bk.sample_size_okamoto` (`criterion="okamoto"`), and McGrath & Burke (2024) relative-margin planning: `bk.sample_size_relative` (Table 1),
  `bk.relative_margin_performance` (exact coverage and expected relative margin; Tables 7, 9, 13), `bk.sample_size_stable` (Table 11, schemes C/D/E).
- Criteria: `bk.prior_expected_width` (Yang, Kang & Puza 2023; all 120 table values reproduce), `bk.interval_score`, `bk.expected_interval_score`,
  `bk.integrated_interval_score` (Hofer & Held 2022; exact incomplete-beta closed forms, uniform or Jeffreys weight). `bk.recommend` gains `pew`,
  `interval_score`, `interval_score_jeffreys` columns, `by=` those, and `prior=`.
- New level-tuned intervals (Konietschke & Brunner 2026; Reiczigel 2003): registry methods `"wilson-tuned"`, `"agresti-coull-tuned"`, `"logit-tuned"`,
  `"clopper-pearson-tuned"` with `tune="acd"` (average coverage exactly 1 − α, an exact root) or `"l2"` (minimum integrated squared deviation), an explicit
  `gamma=` override, and `bk.tune_gamma(n, alpha, family, criterion)`. Reproduces the paper's Table 2 (all bounds, n = 10) and Table 1 (γ\*, coverage
  metrics); the L2 optimum agrees to ~0.003–0.006 in γ and has equal or lower risk than the paper's printed one for three of four families. 43 registry methods in all.
- `tests/test_primary_sources.py`: golden tests read from the page images of Vollset (1993) Table I, Newcombe (1998) Table I, Brown–Cai–DasGupta
  (2001) Table 4, Miettinen & Nurminen (1985) Examples 1–4, Fagerland et al. (2011) Table 3, Blaker (2000) Table 1, Sterne (1954) (260 limits) and
  Casella (1986) Table 1 (210 endpoints). Two published values are misprints and are asserted as such with the reason (Vollset's arcsine cell 0.2097;
  Casella's l₇ = 0.517 for n = 7, α = 0.01, which would break coverage at θ = 0.5); Fagerland's "Miettinen–Nurminen" row is the uncorrected Mee interval.
- Confirmed from the primary texts: Vollset defines the lower Pratt limit as 1 − P_u(n − x) (so DescTools'/DBCI's lower formula is not Pratt's), and
  Brown–Cai–DasGupta prescribe a symmetric (mirror) modification for the modified-Wilson upper limit (so DBCI's missing `1 −` is a bug).
- `paper-explorer/scripts/recent_scan.py` (OpenAlex + arXiv + citers of anchor papers, title-first relevance) and `planning/RECENT_PAPERS_TO_DOWNLOAD.md`.
### Documentation and planning — paper review (2026-10-04)
- `planning/PAPER_LIBRARY.md`: the 79 requested papers merged into one list. 67 arrived in `research/` and were read; 12 are missing and listed with their value. Per paper: how deeply it was read, how it helps, and what could be tested against it. Ranked backlog of 18 items; open items copied to `planning/TODO_COMPETITOR_REPOS_AND_OPEN_ITEMS.md` section 3.
- Findings that change what we said before: `pratt` is the Paulson–Camp cube-root inversion (Pratt 1968, Part II, eq. 10.6), not an inversion of the Peizer–Pratt z-statistics; Guan (2012) is a "generalized score" interval, not a "modified Wilson"; McGrath & Burke (2024) is a planning rule, not an interval; Andersson–Nerman and Schilling–Doi LCO, listed as "text unavailable", are fully specified; the Hawila–Berg interval is not exact and should not be implemented; Zieliński's (2022) interval is exact only on average over θ₁.
- Numerical checks run during the review (not yet in the test suite): Andersson–Nerman expected length 0.3063; Konietschke–Brunner tuned-Wilson table; Yang et al. prior-expected-width and 16/17 tables; Bu & Sun's five worst-case Clopper–Pearson sample sizes; Mattner's Theorem 4.1 (0 violations in 12,972 cases); Willink's one-sided columns (48 of 48 cells); Cao et al.'s two Agresti–Min intervals; Wang's Blyth–Still–Casella column. They become tests as the corresponding methods are implemented.
### Fixed — Markdown sources (2026-10-04)
- `docs/faq.md`: `\theta`/`\alpha` had become TAB/BEL characters; `planning/MISSING_METHODS.md`: double-encoded text and a BOM; five display-math blocks
  (`bayes`, `blaker` ×2, `bootstrap`, `waldt`) were glued to the prose below them and rendered as garbled inline math; a `{doc}` link with `$x$`
  in its text; MyST roles in an autodoc docstring. `tests/test_docs_hygiene.py` guards these (and Python docstrings) from now on.
### Added — two proportions, performance gate, property tests (2026-10-03)
- **Difference of two independent proportions** (`binomcikit.twoprop`: `diff_interval`, `diff_ci`, `list_diff_methods`): Wald, Wald-cc,
  Agresti–Caffo, Newcombe hybrid score (±cc), Mee and Miettinen–Nurminen score intervals, plus Haldane, Jeffreys–Perks, Hauck–Anderson,
  Brown–Li and the Miettinen–Nurminen/Brown–Li blend (12 methods). Wald/Agresti–Caffo/Newcombe agree with
  `statsmodels` to 1e-12, the `-cc` forms with DBCI to 1e-9, and both score methods solve their defining equation to ~1e-15
  (DBCI's score limits satisfy it only to 1e-4–1e-5; `statsmodels`' `score` option raises on ordinary tables such as 7/10 vs 3/12).
  Also reproduces 88 published intervals (Newcombe 1998 Table II as recast in the SAS paper, plus SAS output) to 4 decimals. Page `docs/methods/two_proportions.md`; ~90 tests in `tests/test_twoprop.py` (oracles, equation residual, Hypothesis properties, exact coverage).
- `benchmarks/regression_check.py`, `benchmarks/baseline.json` and a weekly `.github/workflows/benchmark.yml` that fails when a tracked
  call is more than 2x slower than the baseline (timings are divided by an in-process calibration workload). `.pre-commit-config.yaml`.
- Coverage 64.8% to **84.7%** (CI floor 60% to 80%): `tests/test_plot_smoke.py` (every drawable plotnine function), `tests/test_ci_input_validation.py` (bad arguments to every `ci*` function; the R reference only enforces `c <= 1/(2n)` in `ciCSC`/`ciCAll`, and the port mirrors that) and the new extension tests.
- Property tests `tests/test_limits_ci_property.py` (`limits` == `ci` table == `interval` row for random n/alpha/method) and
  `tests/test_lazy_plotting.py`. `benchmarks/competitors/` (re-runnable competitor measurements; report in `planning/COMPETITOR_REPOS.md`).
### Changed
- New registry method `"arcsine-shifted"` (3/8-shifted-centre arcsine, the one DescTools and DBCI call `arcsine`): reproduces DescTools' recorded
  84/101 limits to 1e-15 and DBCI's for every x.
- **`import binomcikit` no longer imports plotnine**: the plotting functions resolve on first access (PEP 562; `_lazy.py`). A core install
  without plotnine behaves as before (plot names absent from `__all__`).
- The `LABB`/`UABB`/`ZWI` flag columns are built by lookup instead of `np.where(...).astype(object)`: `bk.ci(..., method="wilson")` at
  n = 10,000 went from ~4 ms to ~0.5 ms (n = 100: ~250 to ~150 us).
- Sterne (n = 1000: 6.7 s to 0.28 s), full-table betting (n = 1000: ~80 s to ~16 s, numba `prange`, bit-identical for a seed) and
  `cialr`/`ciatw`/`cialt`/`ciclt`/`cictw` (vectorised, verified against the old loops).
### Added — extended methods, planning, benchmarks (2026-10-01)
- `binomcikit.ext`: 34 registry methods (`methods.py`; hooked into `ci()`, Plotly and the access layer) — closed-form, bounds
  (Hoeffding/Bernstein/Chernoff), likelihood (r\*, Cressie–Read), exact (Sterne, Blyth–Still–Casella, length-optimal),
  Pires & Amado's set, coverage-adjusted CP (Thulin), randomised, and betting/mixture confidence sequences; `limits.py`
  (limit-table API) and `planning.py` (PASS/SAS-style sample size, width probability, exact/z tests, TOST, success-run, Bayesian).
- Docs: `methods/{extended,extended_approx,extended_exact,betting}.md`, `planning.md`, `use_cases_by_industry.md`, `benchmarks.md`;
  `comparison.md` rewritten (the earlier "first in Python" claim is refuted by DBCI). Planning notes: `MISSING_METHODS.md`, `ADOPTION_PLAN.md`.
- `benchmarks/bench_competitors.py` (+ `results.json`, `RESULTS.md`).
### Fixed
- **Blaker interval could return an inner crossing** (γ(x,θ) is non-unimodal, so single-root search under-covers): limits now scan
  outward-in from the Clopper–Pearson bound and bisect the last sub-interval; the single-x path was changed the same way.
  Regression tests in `tests/test_blaker.py`.
### Changed
- Vectorised the base/adjusted/continuity-corrected closed-form and Bayesian whole-table paths; exact limits use the
  U(x)=1−L(n−x) symmetry; numba kernels are compiled lazily. 721 tests pass; `ruff`/`black` clean; docs build clean
  (the only warning was an unreachable external intersphinx inventory).
### Research notes — real-world use case & positioning (2026-09-28)
Findings from grounding "is any of this actually used/researched" against current (2026) sources,
prompted by a request to assess the project's real-world relevance — recorded here since they inform
what to build next, not because they're a code change.
- **The underlying methods are already load-bearing, beyond the FDA/SAS/production-ranking evidence
  already in `planning/RESEARCH.md`:** Adobe's Experience Platform experimentation service and
  **Optimizely** (a major commercial A/B-testing platform) have both adopted always-valid p-values /
  betting-based confidence sequences for continuous experiment monitoring — production infrastructure,
  not academic curiosities.
- **New angle: LLM evaluation.** OpenAI Evals and EleutherAI's eval pipeline have started using
  confidence-sequence-based stopping for adaptive benchmark sizing. There is active, public frustration
  in the field (2026) about how badly binomial-proportion statistics are usually handled in benchmark
  reporting — e.g. a widely-discussed finding that 80% on 100 test cases has a 95% CI of roughly
  71–87%, and leaderboard models are routinely reported as different while their intervals overlap.
  Pass/fail-per-example is a binomial proportion; this is exactly binomcikit's domain.
- **Active research, not a settled field:** "safe anytime-valid inference" is described in the current
  literature as rapidly growing; a 2024 rare-event binomial-CI paper made it into *The American
  Statistician* (peer-reviewed), still comparing Wilson/Jeffreys/CP tradeoffs; the LLM-eval-statistics
  sub-area has multiple arXiv papers from recent months (benchmark CI width, measurement error in eval
  pipelines, effective-sample-size gains for adaptive evaluation).
- **The idea:** binomcikit fits a currently underserved niche it wasn't designed for — LLM benchmark
  sizing and comparison. "How many eval examples to reliably detect a 3-point accuracy gap between two
  models?" is exactly `sample_size()`/`power()` on a binomial proportion; people in that space currently
  roll ad hoc bootstrap-only CIs or naive normal approximations (the same Wald boundary pathology this
  package's own docs already explain) rather than reach for a real toolkit. A tutorial targeting this
  (`docs/tutorials/`) would cost near-zero — every tool it needs (`sample_size`, `power`, `compare`,
  Wilson-as-default) already exists — and could reposition the README/homepage alongside the existing
  clinical/quality-control framing.
- **Recommendation on sequencing:** slot that tutorial in *before* Phase 2 (Streamlit), not after — it's
  cheap given what's already built, and it may change what Phase 2 should even be (e.g. a
  benchmark-sizing calculator could matter more to this audience than a general Streamlit GUI). Decide
  Streamlit-vs-alternative after seeing whether the tutorial resonates, not before.
- **TODO, not yet done: the paper-finder/scraper (`paper-explorer/`, a separate gitignored tool, not
  part of this package) needs its search topics expanded to match this angle.** Its OpenAlex pull
  (`scripts/build_corpus.py` / `explorer/openalex.py`) currently targets binomial-CI-method topics only;
  it should also pull "safe anytime-valid inference" / betting confidence sequences and LLM-evaluation-
  statistics literature, so the corpus/novelty analysis reflects this positioning angle too, not just
  the original method-comparison scope. Not actioned this session — noted for later.
- **Actioned (2026-09-28): the cheap, no-new-architecture pieces of the LLM-eval positioning.** New
  tutorial `docs/tutorials/llm_eval_benchmark.md` — a 5-point gap on a 100-question benchmark (78 vs.
  83) has overlapping Wilson intervals and only ~18% power to detect a real gap that size; power
  reaches 80% only around n≈506. New `examples/ci-eval-check/` — a copy-paste GitHub Actions template
  (`compare_eval_results.py` + `example-workflow.yml`) that posts this comparison as a PR comment;
  not an active workflow in this repo (nothing here has eval results of its own to compare). Both
  linked from each other and from the homepage/tutorials-index. **`planning/ROADMAP.md` §10.3 (new):**
  reopens the Phase 2/3 Streamlit-vs-PyQt decision given this research — recommends neither right now,
  ships these two pieces instead, and notes (not yet built) a narrow sample-size/power calculator as
  the likely replacement for Phase 3's original full-library-GUI scope if a GUI is built at all.

### Added
- **Sample-size / power planning — sub-phase 1.12, NEW code beyond R `proportion`**
  (`binomcikit.sample_size`/`power`, access layer). Sample-size determination is a *pre-data* design
  question outside the ported paper's estimation scope; the paper cites a dedicated R package
  (`binomSamSize`) rather than duplicating it. binomcikit adds both: `sample_size(width, alpha, p0,
  method)` finds the **exact smallest n** whose `(1-alpha)` CI is no wider than `width` (binary search,
  evaluated at the single `x` nearest `p0*n` via each method's own `x`-variant dispatcher — deliberately
  *not* the whole-table `_limits` call every other candidate design would reach for, since that would
  make the search cost `O(n_max)` instead of `O(log n_max)` for root-finding methods); `power(n, theta0,
  p_true, alpha, method)` is the exact (not simulated) CI-test-duality companion to 1.11's
  `pvalue`/`reject`. **Verification:** `sample_size(..., method="wald")` matches
  `statsmodels.stats.proportion.samplesize_confint_proportion` exactly across every tested case — a
  genuine independent oracle; every other method is checked against its own defining minimality property
  directly (`width(n) <= target`, `width(n-1) > target`). `power` is cross-checked against an independent
  brute-force sum built from `reject()` (matches to floating-point precision). New
  `docs/access_layer.md` section, 3 glossary terms, 25 tests (`tests/test_sample_size_power.py`).
  **Both exclude the bootstrap family**, same rationale as `pvalue`/`reject`.
  - Incidentally surfaced (via stress-testing `sample_size`'s search to `n_max=100,000`) a real,
    pre-existing bug in `cilrx`/`cilr` — root-caused and fixed in the same session; see **### Fixed**
    below.
- **Frequentist p-value tests — sub-phase 1.11, NEW code beyond R `proportion`**
  (`binomcikit.pvalue`/`reject`, access layer). The 2017 paper treats CIs and tests as interchangeable
  by CI-test duality and explicitly omits separate test functions; binomcikit adds them anyway, defined
  **directly from each method's own CI** (the smallest α at which θ₀ falls outside the `(1-α)` interval)
  — so `pvalue`/`reject` work for **any** registered method (Wald through Blaker), not just ones with a
  closed-form test formula, and are guaranteed by construction to agree with `bk.ci`. **Verification:**
  not checked against `scipy.stats.binomtest`'s default two-sided p-value — that uses a different
  ("minlike") convention that genuinely disagrees with the equal-tailed construction used here (locked
  in by a test asserting binomcikit's Clopper-Pearson p-value is exactly 2× scipy's at a case where they
  diverge). Instead verified against: (1) the standard closed-form equal-tailed formula
  `2*min(P(X<=x), P(X>=x))` for `method="exact"` (an independent, textbook formula); (2) the one-sided
  tail probabilities matching `scipy.stats.binomtest(alternative="less"/"greater")` exactly (the
  convention every implementation agrees on); (3) the CI-duality property itself, checked directly
  across 10 methods. Also **documents and tests a genuine, expected divergence**: Wald's p-value differs
  from Wilson's/Clopper-Pearson's by ~2-3 orders of magnitude for the same `(x, n, theta0)`, because
  Wald's variance is estimated at p̂ rather than θ₀ — exactly the "duality is only approximate for some
  methods" gap ROADMAP.md names as the reason to add these functions at all. New `docs/access_layer.md`
  section + 2 glossary terms (`CI-test duality`; `p-value`/`null hypothesis` already existed). 30 new
  tests (`tests/test_pvalue.py`). **Performance note:** each call re-evaluates the method's whole CI
  table via bisection on α — near-instant for closed-form methods, noticeably slower (documented in the
  `pvalue` docstring) for methods that root-find per row internally (Clopper-Pearson/Mid-P, LR, Blaker).
- **Bootstrap confidence intervals — sub-phase 1.10, a NEW method beyond R `proportion`**
  (`binomcikit.ci.bootstrap`, `ciboot`/`cibootx`, `method="boot"`). Three variants behind one `kind`
  parameter: `"percentile"`/`"bca"` — the ordinary nonparametric bootstrap, a thin wrapper around
  `scipy.stats.bootstrap` (oracle-verified: matches scipy's own output exactly, same seed in → same
  limits out) — and `"smooth"` (default) — Wang & Hutson's (2013) smooth-quantile bootstrap [25],
  implemented directly from the paper's primary text (Section 2, verified via
  [PMC4789773](https://pmc.ncbi.nlm.nih.gov/articles/PMC4789773/), not a secondary summary), including
  its median-unbiased estimator (Eq. 8, checked against the paper's own closed-form boundary formulas
  as an exact identity) and its fixed cubic B-spline (Eq. 7, knots/coefficients transcribed exactly).
  **No third-party oracle exists for `kind="smooth"`** — this is flagged explicitly in
  `docs/methods/bootstrap.md` and `docs/under_the_hood.md`, and verified instead by (1) the MUE
  boundary identity, (2) rough agreement with the oracle-verified percentile/BCa away from the
  boundary, and (3) the specific property it exists for: a **non-degenerate interval at x = 0 / x = n**,
  exactly where the ordinary bootstrap (verified to) collapse to zero width. Wired into the full metric
  suite (`covpboot`, `lengthboot`, `pcopbiboot`, `errboot`), the `ci()` dispatcher, and the Plotly
  layer (`"boot"`, `"boot-percentile"`, `"boot-bca"`); deliberately **excluded** from
  `compare()`/`recommend()`'s default method list (stochastic + much slower than every closed-form
  method — pass `methods=[..., "boot"]` explicitly). Also added `point_estimate(x, n, "mue")`, the
  median-unbiased estimator, to the access layer. New `docs/methods/bootstrap.md` (two-core page,
  worked example reproducing the boundary contrast) and `bootstrap_coverage.png` (percentile vs.
  smooth vs. Wilson — the smooth variant tracks Wilson; percentile plunges to ~0.85 coverage near
  θ ≈ 0.1/0.9). Seven new glossary terms (`bootstrap`, `resampling`, `percentile interval`, `BCa`,
  `median-unbiased estimator`, `smooth quantile function`, `B-spline`). 25 new tests
  (`tests/test_bootstrap.py`): the MUE identity, scipy-oracle equality for percentile/BCa, the
  boundary-collapse property, cross-agreement away from the boundary, dispatch, and metric-suite
  inheritance.
- **Coverage measurement in CI.** Added a dedicated `coverage` GitHub Actions job (`pytest-cov`,
  branch coverage, Python 3.12/Ubuntu) that uploads the XML report as a build artifact and fails
  the build below 60%. Baseline measured 2026-09-28: **64.8% branch coverage** (4,171 statements,
  1,464 branches); the legacy plotnine `*_graph.py` modules (4–8% covered, slated for retirement)
  are the main drag — the numeric core is meaningfully higher. `pytest-cov` moved from `[dev]`-only
  into the `[test]` extra; `[tool.coverage.run]`/`[tool.coverage.report]` added to `pyproject.toml`.
  README gained a coverage badge; documented in `docs/under_the_hood.md` ("Coverage").

### Fixed
- **The Likelihood-Ratio interval (`cilrx`/`cilr`) silently returned an almost-`[0, 1]` interval for
  large `n`** (confirmed broken between `n=25,800` and `n=26,000`; every documented/tested case before
  this was `n <= 30`). Root cause: the MLE step minimized the *raw* likelihood
  (`scipy.stats.binom.pmf`), which underflows to exactly `0.0` for large `n` away from the true value —
  `scipy.optimize.minimize_scalar` then converged to an arbitrary point in that flat zero region
  (observed: `p≈1.0` for a true value of `0.5`), corrupting the whole interval. Found incidentally while
  stress-testing sub-phase 1.12's `sample_size` search up to `n_max=100,000`; a systematic audit of every
  `scipy.optimize` call in the package then found the identical pattern in `cialr` (`adj_n.py`, the
  *adjusted* LR) and confirmed its single-`x` sibling `cialrx` (`adj_n_x.py`) was **not** affected (it
  already used the log-likelihood for this step). **Fix, both places:** the binomial MLE has a closed
  form (`x/n`, or `(x+h)/(n+2h)` adjusted) — no optimization needed — and the two endpoints are now found
  via `scipy.optimize.brentq` on the signed log-likelihood, which underflow cannot fool the way
  minimizing an absolute difference can. Verified correct to `n=1,000,000`; also faster (~2ms/call
  regardless of `n`). New regression tests in `tests/test_golden_paper.py`; the `n=5` golden-value tests
  are unaffected. `cialr`/`cialrx` also gained their first test coverage in this fix (previously zero).
  Full writeup: `docs/under_the_hood.md` "Sample-size / power".
- **Known issue, found during the audit above, not fixed (low severity):** `ciblaker`/`ciblakerx` raise
  instead of returning a result for `alpha` roughly above `1 - 1e-10` — an essentially meaningless
  confidence level nothing in this package ever requests; `pvalue`/`reject`/`sample_size`/`power` already
  guard against it defensively. See `docs/under_the_hood.md`.

### Changed
- **Executable documentation (MyST-NB).** Worked examples in the docs now run at build time against the
  installed package (```{code-cell}``` blocks), so the tables and numbers shown are generated from the
  real `binomcikit` and cannot drift from the code (a broken example fails the build). Set up the theme
  fixes alongside: removed the "edit this page" / "view source" links, and made the five sidebar section
  headers collapsible (`docs/_static/custom.{css,js}`). RTD now installs the package so it can execute.
- **Docs content depth — a "probability from zero" Foundations series and a growing theory track.**
  Rebuilt `foundations/` from one thin page into a five-page beginner course (proportion & p̂ → the
  binomial pmf → sampling variability → what a confidence interval *really* means → coverage), each an
  *executed* page ending in a "Check yourself" quiz, with a repeated-sampling caterpillar simulation and
  a from-scratch exact-coverage computation. Extended the **"Methods & Mathematics"** theory track: after
  the normal-approximation page, added fully worked, executed pages on **test inversion** — deriving the
  Wilson (score) and likelihood-ratio intervals as *the values a hypothesis test does not reject*, showing
  numerically that both beat Wald and share the χ²₁ cutoff — and on **exact methods & discreteness** —
  why binomial coverage is a jagged step function, Clopper–Pearson vs Mid-P vs Blaker, with Blaker's
  acceptability function γ(x,θ) reproduced from scratch and shown to nest inside (dominate) Clopper–Pearson —
  and on **variance-stabilising / transformed intervals** — the delta method as the engine (deriving that
  arcsin√p is *the* stabiliser), arcsine's constant-width interval and its zero-width collapse at the
  boundary, and the logit/expit interval that stays inside (0,1) — and on **the Bayesian view** — Beta–Binomial
  conjugacy, the standard priors, credible-vs-confidence intervals, and the convergence result that the
  Jeffreys credible interval matches Wilson's *frequentist* coverage — and closes with a **coverage-theory**
  capstone: mean vs minimum coverage (why the mean lies), the slow non-convergence of worst-case coverage
  (Brown–Cai–DasGupta), one-sided vs two-sided miss rates, and the adjustment (h) and continuity (c) repairs.
  The **"Methods & Mathematics" theory track is now a complete seven-chapter series**, so every method page's
  "deeper maths" link resolves. Also deepened Foundations into a five-page "probability from zero" beginner
  series, and added a **Tutorials & cookbook** section — worked, executable scenarios (A/B test, quality
  control via posterior probability, the zero-events rule of three, and choosing a method with
  `compare`/`recommend`) plus a copy-paste recipe cookbook. New colourblind-safe teaching figures and four
  new glossary terms (`hypothesis test`, `discreteness`, `conjugate prior`, `sampling variability`). Full
  site still builds clean under `-W`.
- **Documentation overhaul.** Switched the docs theme to **Furo** — a collapsible left-sidebar nav
  (hamburger on mobile) with a deliberately minimal top bar, replacing pydata-sphinx-theme's crowded
  top navbar. Reorganized the site into five clear groups (*Start here · Guides · Methods · The maths ·
  Reference*), consolidated redundant pages (merged the three "which method" / Bayesian / intro
  surfaces, removed the `user_guide/` folder), rebuilt the landing page as a six-card hub, and added an
  "at a glance" method cheat-sheet table. Fixed a homepage layout bug (a raw `<div align="center">`
  followed by a blank line broke the article nesting) by emitting the banner via `{raw} html`. Pinned
  the docs toolchain (`sphinx<10`, `sphinx-design<1`, `furo`) so builds stay reproducible. Full site
  builds clean under `-W`.

### Added
- **PEP 561 typing** — a `py.typed` marker (shipped via package-data) plus inline type hints on the
  public surface: the `ci()` dispatcher, `plot_ci` / `plot_coverage`, and the whole `access` layer, so
  downstream type checkers pick up binomcikit's signatures. (The internal 1xx–6xx grid functions share
  uniform `(n, alpha, …)→DataFrame` signatures and are hinted incrementally.)
- **Access / usability layer** (`binomcikit.access`) — modern conveniences the R original lacks, none
  adding new statistics: `from_data` / `from_counts` (build `(x, n)` from raw 0/1 data), `point_estimate`
  (mle / Agresti–Coull / Jeffreys / Laplace), `posterior` + `prior` (Beta-posterior summaries and
  named-prior lookup), `coverage_curve` / `length_curve` (the numbers behind the plots, as tidy
  DataFrames), `compare` (every method's interval for one x, side by side) and `recommend` (rank methods
  by measuring them on the metric engine — narrowest *among adequately-covering* methods, closest
  coverage, or highest guaranteed coverage). Documented in `docs/access_layer.md`; `tests/test_access.py`.
- **Blaker's exact interval — a NEW method, beyond the R `proportion` package** (sub-phase 1.9,
  `binomcikit.ci.blaker`). An exact interval whose coverage is guaranteed ≥ 1 − α and that is provably
  **nested inside Clopper–Pearson** (never wider, usually shorter) — it *dominates* Clopper–Pearson.
  Implemented as `ciblaker` / `ciblakerx` from Blaker (2000) [15] by root-finding the acceptability
  function, wired into the `ci()` dispatcher, the Plotly layer, and — via the shared limit-producer
  contract — the full metric suite (`covpblaker`, `lengthblaker`, `pcopbiblaker`, `errblaker`) with no
  per-method metric code. Verified by its two defining theorems (nesting ⊆ CP; coverage ≥ 1 − α on a θ
  grid) plus frozen `BLAKER_N5` limits (`tests/test_blaker.py`). Two new glossary terms
  (`acceptability function`, `nested interval`) and a `docs/methods/blaker.md` page flagged as new.
- **High-level `ci(x, n, method=…)` dispatcher** over every CI method (`binomcikit.ci`).
- **Optional `[fast]` numba accelerator** (`_accel.py`) for the large-*n* coverage kernel, with a
  transparent numpy fallback and a test proving they agree to 1e-9. Rationale + numbers:
  `benchmarks/` (numba reaches compiled-native speed — 176 ms vs Haskell 380 ms vs numpy 7762 ms).
- **Documentation scaffold**: a "probability-from-zero" Foundations track, a Glossary that links
  every technical term, the first method page (**Wald**, `docs/methods/wald.md`) with an embedded
  coverage figure, and a method-selection guide.
- **Wilson (Score) method page** (`docs/methods/wilson.md`, sub-phase 1.2) — two-core *Use it /
  Understand it* page with the score-test derivation, a Wald-vs-Wilson coverage figure, and three new
  glossary terms (`null hypothesis`, `score test`, `test inversion`). Wilson is the recommended
  default and now leads the method-selection table.
- **ArcSine method page** (`docs/methods/arcsine.md`, sub-phase 1.3) — two-core page with the
  delta-method derivation of the variance-stabilising transform (and why the `sin²(φ)` back-transform,
  *not* `sin²(φ/2)`, is correct), a Wald-vs-ArcSine-vs-Wilson coverage figure, and two new glossary
  terms (`variance-stabilising transformation`, `back-transformation`). **Added an independent golden
  oracle for ArcSine** (`ARCSINE_N5` in `tests/cases.py`, two tests in `tests/test_golden_paper.py`)
  — no third-party library implements arcsine, and one test pins its signature boundary collapse.
- **Logit-Wald method page** (`docs/methods/logit.md`, sub-phase 1.4) — two-core page with the
  delta-method derivation on the log-odds scale (SE = 1/√(n·p̂·q̂)) and the exact one-sided
  Clopper–Pearson substitution used at x = 0, n where logit is undefined; a Wald-vs-Logit-vs-Wilson
  coverage figure showing logit's mild conservatism; four new glossary terms (`odds`, `log-odds`,
  `expit`, `Clopper–Pearson`). **Added an independent golden oracle for Logit** (`LOGIT_N5`, two tests)
  — no third-party library implements it, and one test pins the boundary substitution + no-ZWI property.
- **Wald-T method page** (`docs/methods/waldt.md`, sub-phase 1.5) — two-core page with the Pan (2002)
  Satterthwaite-d.o.f. derivation (a Student-*t* quantile replacing the normal `z`, plus the
  `(x+2)/(n+4)` boundary modification); a Wald-vs-Wald-T-vs-Wilson coverage figure showing it fixes
  Wald's sag but over-covers at the edges; three new glossary terms (`t-distribution`,
  `degrees of freedom`, `Satterthwaite approximation`). **Added an independent golden oracle for
  Wald-T** (`WALDT_N5`, two tests) — verified against a fresh reimplementation of the Pan formula;
  one test pins the *t*-widening (wider than Wald) and no-ZWI properties.
- **Likelihood-ratio method page** (`docs/methods/lr.md`, sub-phase 1.6) — two-core page with the
  test-inversion derivation (Wilks' theorem, the z² cutoff, and why LR has **no continuity-corrected
  variant**); a Wald-vs-LR-vs-Wilson coverage figure showing LR tracks Wilson closely; three new
  glossary terms (`likelihood`, `likelihood-ratio statistic`, `Wilks' theorem`). **Added an
  independent golden oracle for LR** (`LR_N5`, two tests) — the numerical limits are cross-checked
  against an independent `brentq` root-find, plus a test that the interval brackets the MLE.
- **Exact interval method page** (`docs/methods/exact.md`, sub-phase 1.7) — two-core page for the
  tunable exact family: Clopper–Pearson (`e = 1`), Mid-P (`e = 0.5`), and the tail equations they
  solve; a Clopper–Pearson-vs-Mid-P-vs-Wilson coverage figure; three new glossary terms
  (`tail probability`, `Mid-P`, and an expanded `Clopper–Pearson`). Added a statsmodels cross-check
  (`e = 1` reproduces `method="beta"` exactly) and a Mid-P golden oracle (`MIDP_N5`, narrower than CP).
- **Plotly plotting layer now supports the exact family** (`plot_ci`/`plot_coverage` accept `exact`,
  `cp`, `clopper-pearson`, `midp`, `mid-p`), with parametrized regression tests over every ported method.
- **Bayesian credible-interval method page** (`docs/methods/bayes.md`, sub-phase 1.8) — two-core page
  on the Beta(x+a, n−x+b) posterior, the quantile vs HPD interval, the Jeffreys prior, and a
  Jeffreys-vs-flat-vs-Wilson coverage figure. Added a statsmodels cross-check (Jeffreys quantile CI
  reproduces `method="jeffreys"` exactly) and an HPD-properties test (1 − α mass, never wider than the
  quantile interval). Seven new glossary terms (`credible interval`, `posterior mean`,
  `highest posterior density interval`, `Bayes factor`, `empirical Bayes`, `posterior probability`,
  `posterior predictive`).
- **New "Bayesian toolbox" documentation page** (`docs/bayesian_toolbox.md`) — a tour of the package's
  headline novelty: the credible interval, empirical Bayes, the six Bayes-factor formulations,
  posterior probabilities, and the posterior predictive, with a when-to-use-what table. Wired into the
  main nav; the Plotly layer also gained `bayes`/`jeffreys` coverage support.
- **Plotly plotting layer** (`binomcikit.plot_ci`, `binomcikit.plot_coverage`) — the forward,
  interactive path that replaces plotnine method-by-method; lazy-imports plotly (optional).
- **"Under the hood" technical docs** (`docs/under_the_hood.md`) logging the validation strategy
  (four oracles + the numba==numpy agreement test), the numba acceleration and threshold, the
  plotting migration, the install extras, reproducibility, and CI.
- **CI**: OS × Py 3.9–3.13 matrix with ruff + black, a core-import-without-plotnine job, a `[fast]`
  job, and a Trusted-Publishing (OIDC) release workflow.
### Changed
- **Vectorized the coverage & expected-length metric engines** over the (x, θ) grid — test suite
  ~3× faster, numerically identical.
- **Plotting is now optional**: `plotnine` moved to the `[plots]` extra; the core install imports
  with no plotting stack.
### Decided
- Language/backend: **Python core + optional numba**; no Rust/C++/Haskell rewrite (see `benchmarks/`).

## [3.0.8] — 2026-07-23
### Changed
- **Corrected the `empericalBA` / `empericalBAx` misspelling** inherited from the R
  package. The public names are now **`empiricalba` / `empiricalbax` only**; the
  misspelled R-parity aliases have been removed. The R spelling is retained purely as
  provenance (docstrings and `tests/r_exports.txt`).
- **Packaging metadata overhaul:** added `keywords`, scientific `classifiers`,
  dependency floors (`numpy>=1.22`, `scipy>=1.8`, `pandas>=1.4`, `plotnine>=0.10`),
  and split authors into individual entries.
- Version set to **3.0.8** across `pyproject.toml`, `binomcikit.__version__`, and
  `CITATION.cff`.

### Added
- **Phase-0 test hardening (E):** canonical reference cases (`tests/cases.py`),
  golden values transcribed from the source paper's Table 2
  (`tests/test_golden_paper.py`), and property-based tests via Hypothesis
  (`tests/test_properties.py`).
- `viz` optional dependency extra (`plotly`) for the interactive backend.
- Test/dev extras now include `hypothesis`.

### Decided (implementation scheduled for Phase 1)
- **Plotting will migrate from `plotnine` to `plotly`** — a better fit for the
  Streamlit app (goal 2) and PyQt embedding (goal 3), and interactive. The code
  migration and moving plotting to an optional extra are coupled to the per-plot
  rewrite (which needs visual verification), so `plotnine` remains the plotting
  engine until Phase 1.

### Deferred to post-completion (Phase 0 parts A/B/C)
- **A** — rotate the once-plaintext credentials.
- **B** — fix the ArcSine back-transform formula in `README.md` (code is already correct).
- **C** — relicense to GPL-2 (upstream `proportion` is GPL-2-only) + author attribution.
  These were moved to *after* the package is complete, per project decision.

## [2.0.9] and earlier
- Surface-complete Python port of the R `proportion` package (all 305 exports; six
  families: CI, coverage probability, expected length, p-confidence/p-bias, error,
  Bayesian), validated against `statsmodels` with golden + smoke + completeness tests.
