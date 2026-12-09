# TODO (not started): competitor-repo deep dive, and everything still open

> Written 2026-10-01 at the user's request. **Section 1 was carried out on 2026-10-03: see `planning/COMPETITOR_REPOS.md` (not done: dependents/libraries.io/citations, R-only packages other than DescTools, commercial tools, large-n 10^5-10^6 speed runs, extra-language oracle checks).** Section 2 collects every open item
> from the 2026-10-01 session so none is lost.

## 1. Competitor repository deep dive (planned)

**Goal:** clone every comparable package from GitHub (DBCI first), measure how alive and used each one is, run a SWOT on each,
and turn the weaknesses into concrete improvements for binomcikit.

### 1.1 Scope: the packages to clone

| Package | Notes |
|---|---|
| DBCI (`diff_binom_confint`) | the closest competitor (16 methods); first priority |
| `binomial_cis` | closed at pyOpenSci pre-review as "uncertain scope" |
| `pynomial` | PyPI name is a different package; locate the right GitHub repo |
| `binoculars` | its "wilson" is not identical to standard Wilson (parity 6e-7 to 2e-6) |
| `confseq` | betting/confidence sequences; pip build failed here |
| `statsmodels` (`proportion_confint`) | clone only the relevant modules, not the whole repo |
| `astropy.stats` (binom_conf_interval) | same |
| `scipy.stats` (`binomtest`, `proportion_ci`) | same |
| R/other-language references (`proportion`, `binom`, `DescTools::BinomCI`, `exactci`, `binGroup`) | for oracles and defects; not Python competitors |
| Anything else found by searching GitHub topics (`binomial-proportion`, `confidence-interval`, `clopper-pearson`, `wilson-score`) | catalogue before cloning |

Use `gh` / git clones into a scratch directory outside the repo (never commit the clones). Pin the commit SHA and date of each clone.

### 1.2 Activity and usage log (per repo, with date measured)

* Commit history: first/last commit, commits in last 12 months, release cadence, tags, median days between releases.
* Contributors: count, bus factor (share of commits by top contributor), issue/PR response time, open vs closed issues, stale PRs.
* Usage: stars, forks, watchers, GitHub dependents, PyPI/conda downloads (pepy, PyPI Stats, BigQuery if needed), reverse
  dependencies (libraries.io), citations (OpenAlex/Google Scholar), mentions in Stack Overflow/Cross Validated.
* Health: CI status, test count and coverage, supported Python/numpy versions, licence, last supported-Python bump, deprecation warnings on current Python.
* Record everything in a dated table (`docs/` or `planning/`) with the exact query/command used so it can be re-run.

### 1.3 Technical measurements (run, don't assume)

* **Methods:** list of intervals offered; for each, check against our oracles and published tables; log every defect with a minimal repro (known so far: DBCI modified-Wilson, Pratt, Witting, Blaker 1e-5 stepping; DescTools Pratt/Witting).
* **Speed:** extend `benchmarks/bench_competitors.py` to every cloned package: single interval, whole table, coverage curve, large n (10^5, 10^6), cold-import time, first-call (JIT) latency.
* **Memory / storage:** peak RSS during a table at several n (`tracemalloc`/`psutil`), installed size on disk (wheel size, site-packages footprint), dependency count and total dependency size, import time, sdist/wheel size.
* **Accuracy:** parity vs high-precision references (mpmath) at extreme p, x=0, x=n, n tiny and n huge; edge-case and error-handling behaviour (invalid input, NaN, arrays).
* **API / usability:** vectorisation, DataFrame output, typing, docs quality, examples, install friction (build steps, compilers), platform support.
* **Licence compatibility:** GPL vs MIT/BSD implications for reuse and for our own licence decision.

### 1.4 SWOT per package

For each package: Strengths, Weaknesses, Opportunities, Threats, **and a "how binomcikit improves on it" list**, each item tied to
a measurement from 1.2/1.3 (no claim without a number or a repro). Include an honest "where they beat us" column (for example
`bk.ci()` DataFrame overhead versus statsmodels/astropy).

### 1.5 Deliverables

* `docs/competitors/` (one page per package + a summary matrix) or one `planning/COMPETITOR_REPOS.md`.
* Extended `benchmarks/RESULTS.md` and `docs/benchmarks.md` (including memory and storage tables).
* Updated `docs/comparison.md` and `planning/NOVELTY_AND_COMPARISON.md`.
* Defect reports drafted (not filed) for the user to approve before anything is sent upstream.
* A prioritised improvement backlog feeding `planning/ROADMAP.md`.
* Feed the findings to the paper explorer (new anchors/competitor flags).

Rules: verify every number against the raw source; don't implement from memory; don't commit clones; don't file upstream issues without approval.

## 2. Everything still open from the 2026-10-01 session

### Methods not implemented
*Updated 2026-10-04: the primary texts for all five have arrived in `research/` and are fully specified; the list below is now an implementation backlog, not a "text unavailable" list. See section 3 and `planning/PAPER_LIBRARY.md`.*
- [ ] Andersson–Nerman: closed form, verified (expected length 0.3063); see 3.1
- [ ] Schilling–Doi LCO: algorithm in the paper, no offline oracle tables; see 3.3
- [ ] Wang admissible / refined Clopper–Pearson: golden tables printed, R `ExactCIone` is the oracle; see 3.3
- [ ] Guan generalized score (and the Blyth–Still Wald interval): closed form; see 3.1
- [ ] McGrath–Burke: a planning rule (relative margin of error), not an interval; see 3.2

### Performance
- [x] Speed up Sterne (n=1000 ≈ 3.3 s, n=5000 ≈ 82 s) and Blyth–Still–Casella using `scipy.special` ufuncs / numba
- [x] Speed up the full-table hedged betting interval (n=1000 ≈ 80 s)
- [x] Vectorise the remaining adjusted logit / Wald-T / LR (`cialt`, `ciatw`, `cialr`) and continuity-corrected logit / Wald-T (`ciclt`, `cictw`)
- [ ] Reduce `bk.ci()` DataFrame overhead for closed-form methods (currently slower than statsmodels/astropy) and Jeffreys through `ci()` (about 7–8× slower than statsmodels) — partly: flag columns by lookup (Wilson n=10,000 4 ms to 0.5 ms); the rest is pandas frame construction (2026-10-03)
- [x] Add a scheduled benchmark workflow that fails on a >2× regression — done, untested on GitHub (`benchmarks/regression_check.py`, `.github/workflows/benchmark.yml`)

### Unverified items
- [x] Investigate why pynomial (4e-4 to 1e-2) and binoculars (~1e-6) differ from standard Wilson/Wald/AC; astropy Wald differs by ~1e-3 — done: harness mistakes and conventions, see `planning/COMPETITOR_REPOS.md` section 5
- [ ] Commercial-tool rows still marked unverified: JMP, nQuery, Epi Info, StatXact
- [ ] SAS documentation PDF could not be downloaded; planning parity relies on the sources already read, so re-verify against the PDF

### Docs / release / signals (see `planning/ADOPTION_PLAN.md`, all need the user's decision)
- [ ] Release 3.1.0 to PyPI (bump version in `pyproject.toml`, `CITATION.cff`, `docs/conf.py`, `__init__`); Trusted Publishing
- [ ] Zenodo DOI; conda-forge feedstock
- [ ] Update `paper.md` (replace "first in Python"; add verification table, benchmark, Blaker finding); consider an arXiv stat.CO preprint — draft rewritten 2026-10-03 for the authors to review; arXiv preprint not started
- [ ] pyOpenSci review → JOSS
- [ ] File upstream issues (DBCI, DescTools) after approval
- [ ] Three notebooks/posts; Cross Validated / Stack Overflow answers; newsletter pitches — partly: the A/B tutorial now uses `bk.diff_interval`; notebooks/posts not started
- [ ] Niche integrations: LLM-eval snippet, A/B-testing notebook, zero-failure plan guide
- [ ] Licence decision (GPL-3.0 inherited from the R package); Streamlit app decision
- [ ] Engineering signals: coverage 65% → 80%, contribution scaffolding, Dependabot/pre-commit, SemVer policy, mypy, security review, docs search — coverage 84.7% (floor 80), CONTRIBUTING/SECURITY/templates, Dependabot, mypy gate, proposed SemVer policy (`docs/versioning.md`); not done: security review, docs search

### Housekeeping
- [x] Commit the session's work (committed on `main`, not pushed). Still to respect: never commit `previous-work/*.pdf`
- [ ] Re-run `paper-explorer/scripts/build_corpus.py` periodically; it needs `paper-explorer/.env` (never move the key into tracked files)
- [ ] The scorer reads abstracts only; confirm "strong" papers in the full text before citing

## 3. From the 2026-10-04 paper review (`planning/PAPER_LIBRARY.md`)

Each item names the papers that specify it and the printed numbers it can be tested against. Tick an item only when the test exists *and* the docs page is updated (docs are a hard gate).

### 3.0 Done on 2026-10-04 (code uncommitted)
- [x] Exact unconditional difference intervals `chan-zhang`, `agresti-min`, `santner-snell` (`twoprop_exact.py`, `tests/test_twoprop_exact.py`)
- [x] Registry method `mean-pratt` (Vollset), 36 methods
- [x] Primary-source golden tests (`tests/test_primary_sources.py`): Vollset, Newcombe, Brown–Cai–DasGupta, Miettinen–Nurminen, Fagerland, Blaker, Sterne, Casella
- [x] Markdown repair and `tests/test_docs_hygiene.py` (also scans `src/**/*.py`)
- [x] Recent-literature scan (`paper-explorer/scripts/recent_scan.py`) and the two download lists
- [x] Read all 67 supplied papers; combined list `planning/PAPER_LIBRARY.md`

### 3.1 New single-proportion methods (small each)
- [x] `andersson-nerman` one-sample (Andersson 2024), done 2026-10-04, code uncommitted; [ ] optional two-sample version (Andersson 2025, experimental: it under-covers at p2 = 0.1). Tests: expected length 0.3063 at n=40, p=0.5; coverage ≥ Wilson on a grid
- [x] (done 2026-10-04, code uncommitted) `guan` generalized score, a = 0.3 (Guan 2012) and `wald-bs` Blyth–Still Wald (Guan eq. 3 / Vollset WBS). Tests: Vollset Table I WBS row
- [x] (done 2026-10-04, code uncommitted) Level-tuned intervals `tune="l2"|"acd"` for Wilson, Agresti–Coull, logit, Clopper–Pearson (Konietschke & Brunner 2026; Reiczigel 2003). Tests: Konietschke Table 2 (n=10, all x); the Wilson/ACD column already reproduces by hand
- [x] (done 2026-10-04) Docs only: reword `pratt` everywhere as the Paulson–Camp cube-root inversion (Pratt II eq. 10.6). Done in the `ciprat` docstring and `extended_approx.md`; check the other pages that say "Pratt's normal approximation"
- [x] (done 2026-10-04; Mattner bound pinned in `tests/test_primary_sources.py`) Docs only: cite Mattner Theorem 4.1 (explicit Clopper–Pearson bound, 0 violations in 12,972 cases), Coppola & Mazo (use Clopper–Pearson, not conformal, for safety certification), Shekhar & Ramdas (betting optimality), Anscombe's variance note on the `arcsine-shifted` row

### 3.2 Planning layer
- [x] (done 2026-10-04, code uncommitted) `sample_size(..., criterion="worst")`: smallest n whose worst-case Clopper–Pearson width over all x is ≤ the target, plus the Okamoto bound as a baseline (Bu & Sun 2024). Tests: five (ε, δ) pairs already reproduce exactly (76, 402, 680, 9701, 16684)
- [x] (done 2026-10-04, code uncommitted; Table 1, 7, 9, 11 (p*=0.1), 13 reproduce) Relative margin of error ε_R = ε/p* (McGrath & Burke 2024) with their Tables 1, 10, 11 as tests
- [x] (done 2026-10-04, code uncommitted; `compare` is per-observed-x so the criteria went to `recommend`) Criteria in `compare`/`recommend`: prior expected width (Yang et al. 2023; 12 table values already reproduce) and the interval score (Hofer & Held 2022)
- [ ] After Liu 2025 arrives: Wilson-based sample size with assurance

### 3.3 Exact and optimal intervals (medium to large)
- [x] (done 2026-10-04, code uncommitted) Wang's admissible exact interval, refined Clopper–Pearson (Wang 2014, Wang et al. 2025): reproduces Table 1 (n=8), Table 2, n=1000/1001 middle outcomes and the n=2514 example. **Correction:** [0.4689, 0.5301] is for n=**1001** (n=1000 gives [0.4693, 0.5307]). Not done: Poisson and hypergeometric versions (3.3 item 3); not compared with R `ExactCIone` (no R here)
- [x] (done 2026-10-04, code uncommitted) LCO (Schilling & Doi 2014): n=20 worked example, Tables 1 and 2, the n=12 BSC comparison and the n=21 nesting violation reproduce. Not tested: Crow's counter-example (Crow's interval is not implemented). New finding: our `bsc` is longer than LCO in 14 of 180 cases
- [x] (done 2026-10-04, code uncommitted) Poisson (Garwood, mid-P, score, Jeffreys, LAC, admissible) and hypergeometric (M and N; exact and admissible) intervals; Tables 1-2 of Garthwaite et al. and all of Wang et al.'s examples reproduce. Not done: LAC for the negative binomial / logit examples; no R `ExactCIone` cross-check
- [x] (done 2026-10-04, code uncommitted; Chan & Zhang Table 1 restricted columns reproduce) Berger–Boos restriction for the exact unconditional methods (Fagerland 2011; Chan & Zhang restricted-domain columns, γ = 0.001)

### 3.4 Two-proportion and paired data
- [x] (done 2026-10-04, code uncommitted; 19 of the paper's 24 tests, ODT/ODMT omitted because their printed formulas do not reproduce the printed example; the exact interval of Cao et al. 2026 is not available) Paired data: McNemar-family tests and a paired-difference interval (Roldán-Nofuentes et al. 2024; exact interval in Cao et al. 2026, not yet downloaded). Highest-value gap for "compare two models on one test set"
- [x] (done 2026-10-04, code uncommitted) Ratio and odds-ratio intervals, stratified analysis (CMH + Mantel-Haenszel OR/RR), equivalence/TOST and Farrington–Manning non-inferiority (feature parity with `PropTestR`). Not done: exact stratified difference interval (Shao & Ye 2026 not available), Wang–Lu–Xie exact ratio intervals
- [x] (done 2026-10-04, code uncommitted) Verify before adopting: elliptically optimal interval (Mohammed 2026) — verified against all of Tables 2-3 and the Fig. 9 intervals, adopted as `"eo"`; Cao et al.'s fiducial (verified) and most-probable (C0 to 0.1%; the h-function improvement of MP differs from Table 4 at n = 5, see docs) intervals adopted as `"fiducial"`, `"mp"`, `"mp-improved"`, `"mp-final"`
- [ ] Brown & Li "recentered" interval: not implementable from the paper (truncation rule defined for the hypothesised difference); needs the authors' code or a derivation
- [ ] Source the "2/3 Miettinen–Nurminen + 1/3 Brown–Li" blend (it is not in Brown & Li 2005)

### 3.5 New problem areas
- [x] Prevalence with an imperfect test: DiCiccio et al. 2022 done in `seroprevalence.py` (delta, projection, score, phi, LR; Santa Clara Tables 1/2/4 reproduced except projection lower end and LR upper end, see docs). [ ] still open: finite-sample-valid bootstrap grid interval, R~n, Cai et al. 2023 exact method
- [x] PPV/NPV intervals: Gart–Nam, Fieller, delta (= Zhou standard), MOVER-J done in `predictive.py`, golden-tested on the CIfinder worked example. [ ] still open: Walter, Pepe, Zhou continuity-corrected, bootstrap (not reproduced)
- [x] Differentially private proportions: Kao & Reiter 2025 done in `dp.py` (Bayesian, exact, Wald/Wilson-DP; Laplace and discrete Gaussian). [ ] still open: Hall et al. 2026 (not found), clipped-release variants
- [x] Pooled-testing prevalence with Firth correction: Hepworth & Biggerstaff 2017 (the 2026 paper was not found) done in `pooled.py` (Firth/Burrows/Gart/MLE; exact, LR, score, Wald intervals), all published bias numbers reproduced. [ ] still open: the 2026 paper's Firth-based intervals, if it can be obtained
- [x] Sequential: closed-form empirical-Bernstein confidence sequence (Chugg & Ramdas 2025, Theorem 3.3) done as `cibetseq(method="ceb"/"ceb-exact")`, validated by simulation. [ ] still open: A/B asymptotic confidence sequences (Maharaj et al. 2023) only after Waudby-Smith et al. 2024 is obtained

### 3.6 Papers still to obtain (12)
- [ ] Waudby-Smith et al. 2024 (time-uniform CLT): unblocks the A/B confidence sequence
- [ ] Newcombe 1998 (difference), Mee 1984, Witting 1985
- [ ] Liu 2025 (Wilson sample size with assurance), Zieliński 2022 (randomised Clopper–Pearson)
- [ ] Chen 2026, Feng/Leemis 2022, Wang–Lu–Xie 2022, Shao & Ye 2026, Cao 2026, `cicalc`
- [ ] Re-run `paper-explorer/scripts/recent_scan.py` before any release (last run 2026-10-04; the newest month may be missing)

### 3.7 Not recommended (reasons in `planning/PAPER_LIBRARY.md`)
Hawila & Berg 2023 (asymptotic, non-monotone, incoherent); Antwi et al. 2025 (Monte-Carlo-tuned, not reproducible); Zieliński 2022 as an "exact" interval (true coverage ≈ 0.93); Peer & Azriel 2024 (global optimisation, n ≤ 15, 1.5–5% gain); Sungboonchoo & Paichit 2023 (low value)

### 3.8 Housekeeping from this session
- [ ] Commit the 2026-10-04 code and docs (nothing committed; needs the user's go-ahead). Never commit `research/*.pdf`
- [ ] Rotate the OpenAlex API key (it was echoed once in an error URL; the script now redacts it)
- [x] `tools/gen_reference_pages.py` now finds the moved R-package folder (`binomcikit-reference/reference/rpackage`); re-run 2026-10-04 (19 stub pages added, existing pages kept)
- [ ] Benchmarks not re-run with the exact unconditional methods (about 1 s for 35 + 35 observations)
- [x] Stale-text check 2026-10-04: `docs/under_the_hood.md` had a "known issue, not yet fixed" (Blaker crash near alpha = 1) that no longer reproduces, corrected; `benchmarks.md`, `comparison.md` have no stale claims about the new methods. [ ] `tutorials/ab_test.md` could mention the exact unconditional methods (optional)
