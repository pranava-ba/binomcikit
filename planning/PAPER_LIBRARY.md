# Paper library: what we asked for, what arrived, and how each paper helps us

> Prepared 2026-10-04 from `research/` (69 PDF files, 68 distinct). This merges the two download lists
> (`planning/PAPERS_TO_DOWNLOAD.md` = **Old**, `planning/RECENT_PAPERS_TO_DOWNLOAD.md` = **Recent**, numbered R1 to R56) and adds the one paper in
> `research/` that was on neither list. Each paper was opened and read; the "Read" tag says how deeply (see the key). Wherever I could test a claim in the paper against our code, I did, and
> the result is in the entry. Nothing here has been implemented in the package yet; the ranked backlog at the end says what I would do next and what could be checked against which published numbers.

**Key to "Read":** *Full* = read end to end or all the parts that define the method; *Method+tables* = definitions and the numerical tables, not every proof;
*Abstract+skim* = abstract, section structure, conclusions and any formulas I needed; *Manual* = an R package manual.
**Priority:** **P1** = fully specified, checkable against printed numbers, fits the package now; **P2** = useful, needs a design decision or more work;
**P3** = context, documentation or niche; **Skip** = not recommended (with the reason).

## 1. The numbers

| | count |
|---|--:|
| Papers on the Old list | 22 |
| Papers on the Recent list | 56 |
| Extra papers in `research/` on neither list | 1 (Sampson & Gail 2020) |
| **Distinct papers requested or present** | **79** |
| Downloaded (read) | **67** |
| **Not downloaded** | **12** (Section 2) |
| Duplicate / redundant files | 2 (`mathematics-12-00190-v2-1.pdf` is byte-identical to `-v2.pdf`; the image-only copy of Garthwaite 2026 duplicates the Wiley-named full-text copy) |

Things I could check numerically against our code (all pass unless noted): Vollset Table I, Newcombe Table I, Brown-Cai-DasGupta Table 4, Miettinen-Nurminen Examples 1-4, Fagerland Table 3, Blaker Table 1, Sterne's table, Casella's Table 1, Chan-Zhang Table 1, Agresti-Min Table 3 plus two more tables
(Cao et al.), Santner-Snell Table 3 (these were reported earlier), and **new in this pass:** Pratt's own equation (10.6), Andersson-Nerman's expected length (0.3063), Guan's Blyth-Still Wald formula, Konietschke-Brunner's tuned Wilson,
Yang et al.'s prior-expected-width and 16/17 tables, Sotres-Ramos' modified Blaker table, Wang's Blyth-Still-Casella column, Mattner's Theorem 4.1 (12,972 cases, 0 violations), Bu & Sun's five sample sizes,
Willink's one-sided Wald/Wilson/Agresti-Coull/Jeffreys columns (48 of 48 cells).

## 2. Not downloaded

| # | Paper | Why it matters | Where to get it |
|---|---|---|---|
| Old A2 | Newcombe, R. G. (1998). *Interval estimation for the difference between independent proportions: comparison of eleven methods.* Stat. Med. 17, 873-890 | Defines the eleven difference methods our `diff_interval` is built on, and its Table II is the source of 88 of our reference values (we only have them second-hand through the SAS paper) | DOI 10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I (Wiley) |
| Old A5 | Mee, R. W. (1984). *Confidence bounds for the difference between two probabilities.* Biometrics 40, 1175-1176 | Primary source of the Mee score interval; our citation is still from memory | JSTOR (no DOI found) |
| Old A8 | Witting, H. (1985). *Mathematische Statistik I.* Teubner (Beispiel 2.106) | The randomised exact interval behind our `witting` method and upstream report #7 | Library only (book) |
| R3 | Chen, Tang, Chen et al. (2026). *A stochastic-fiducial-smoothing confidence interval for binomial proportions.* Statistical Papers | A new smoothed interval; no abstract in any database, so I cannot say what it constructs | DOI 10.1007/s00362-026-01840-z |
| R7 | Liu, Liu, Liu et al. (2025). *Sample size planning for proportions based on Wilson score confidence intervals with precision and assurance.* Comm. Stat. Theory Methods | Directly extends our planning layer (Wilson-based sample size with assurance, for one proportion and for differences) | DOI 10.1080/03610926.2025.2560629 |
| R10 | Zielinski, W. (2022). *Shortest Clopper-Pearson randomized confidence interval for binomial probability.* REVSTAT 15(1) | The only randomised Clopper-Pearson variant; we have no randomised CP | DOI 10.57805/revstat.v15i1.207 (open access) |
| R11 | Feng, Leemis, Sasinowska (2022). *RMSE-minimizing confidence intervals for the binomial parameter.* Computational Statistics | An interval chosen to minimise RMSE | Open thesis copy: scholarworks.wm.edu/honorstheses/1456 |
| R33 | Waudby-Smith, Arbour, Sinha et al. (2024). *Time-uniform central limit theory and asymptotic confidence sequences.* Annals of Statistics | **Matters more than it looks:** the asymptotic confidence sequence used by the Adobe A/B paper (R36) is defined here, so we cannot implement it from R36 alone | DOI 10.1214/24-aos2408 |
| R47 | Wang, Lu, Xie (2022). *Optimal confidence intervals for the relative risk and odds ratio.* Stat. Med. | Admissible exact ratio intervals; extends the difference work | DOI 10.1002/sim.9617 (author copy: works.bepress.com/weizhen_wang/21) |
| R49 | Shao & Ye (2026). *Exact confidence intervals for risk differences of stratified binomial proportions.* Statistics | Stratified exact difference interval (a feature PropTestR has and we lack) | DOI 10.1080/02331888.2025.2612112 |
| R50 | Cao, Wang, Xie (2026). *A novel exact confidence interval for the difference of proportions in paired data...* Biometrics | Exact interval for **paired** data, which we do not cover at all | DOI 10.1093/biomtc/ujag061 |
| R54 | Fillmore, Sprys, Lythgoe (2025). *cicalc: Calculate Confidence Intervals* (R package) | A new competitor not yet in `COMPETITOR_REPOS.md`; only needed for the competitor table | cran.r-project.org/package=cicalc |

If you can only get a few: **R33** (unlocks the A/B confidence sequence), **Old A2** (closes the last primary-source gap for our two-proportion work), **R7** (planning), **R10**.

---

## 3. Old list: classics and the two-proportion papers

### 3.1 Single proportion

**Old A1 and B: Pratt (1968), *A normal approximation for binomial, F, beta... tail probabilities, II*, JASA 63, 1457-1483** (`pratt1968.pdf`) and **Peizer & Pratt (1968), Part I** (`peizer1968.pdf`). Read: Method+tables. **P3 (documentation fix, settled)**
- **What it settles.** Part II section 10.4 gives the closed-form inversion as equation (10.6), and it is the inversion of the **Paulson-Camp cube-root** approximation, not of the Peizer-Pratt z1/z2 (Pratt states those "cannot be inverted in closed form... except when S = T"). With a = n-x, b = x+1 and z = -1.96, equation (10.6) reproduces our `pratt` upper limit to every digit (n=20, x=5: 0.49108), and the mirror gives our lower limit. This also finally supports upstream reports #6 and #8 from the original text.
- **Action.** Our docs call it "Pratt's normal approximation"; they should say "the Paulson-Camp cube-root inversion in Pratt (1968, II, eq. 10.6), as reprinted by Vollset". Part I (the Peizer-Pratt z1/z2 deviate) is background only.

**Old B: Wilson (1927), JASA 22, 209-212** (`wilson1927.pdf`). Read: Full (5 pages). **P3**
- Confirms our Wilson formula exactly, and Wilson's own boundary remark (for no successes the upper limit is lambda^2/(n+lambda^2), which is what we return). It is also the origin of the "(S+2)/(n+4)" idea that Agresti-Coull later formalised. Cite it from the Wilson page instead of paraphrasing.

**Old B: Sterne (1954), Biometrika 41, 275-278** (`sterne1954.pdf`). Read: Method+tables. **Done.** Our `sterne` reproduces all 260 printed limits (n = 1 to 10, 50% and 90%).

**Old B: Casella (1986), *Refining binomial confidence intervals*, Can. J. Stat. 14, 113-129** (`casella1986.pdf`). Read: Method+tables. **Done.** `bsc` agrees with 209 of 210 printed endpoints; the 210th (n=7, alpha=.01, x=7, printed 0.517) breaks the paper's own coverage requirement and looks like a misprint (documented in the docs and pinned in a test).

**Old B: Blaker (2000), Can. J. Stat. 28, 783-798** (`blaker2000.pdf`). Read: Method+tables. **Done.** Table 1 (mean/minimum coverage and width for Clopper-Pearson, acceptability, adjusted Wald, score at n = 5, 10, 30, 50) reproduces.

**Old A3: Newcombe (1998), *Two-sided confidence intervals for the single proportion*, Stat. Med. 17, 857-872** (`newcombe1998.pdf`). Read: Method+tables. **Done.** Table I (seven methods, four data sets) reproduces; the paper also defines the Wald-cc we use as `cicwdx(c=1/(2n))`.

**Old B: Vollset (1993), Stat. Med. 12, 809-824** (`vollset1993.pdf`). Read: Method+tables. **Done, with two follow-ups.** Table I reproduces for 12 of 13 methods (plus a misprint in one arcsine cell). Follow-ups: (i) the `WBS` (Blyth-Still Wald) row is the formula Guan prints as his eq. (3), which I verified gives Vollset's 0.0036-0.9964 at n=10, x=5, so it can be added; (ii) mean Pratt is already added.

**Old B: Anscombe (1948), Biometrika 35, 246-254** (`anscombe1948.pdf`). Read: Method. **P3.** The variance of arcsin sqrt((r+3/8)/(n+3/4)) is about 1/(4(n+1/2)); our `arcsine-shifted` keeps DescTools' 1/(2 sqrt n) width, so it is *not* Anscombe's interval. A faithful "Anscombe" interval (same centre, half-width z/(2 sqrt(n+1/2))) would be a one-line addition, but there is no published table to verify it against, so I left it out.

**Old A7: Brown, Cai & DasGupta (2001), Stat. Sci. 16, 101-133 with discussions** (`document.pdf`). Read: Method+tables. **Done.** Table 4 (lambda_x values) reproduces; the "symmetric prescription" for the modified-Wilson upper limit confirms upstream report #1 (DBCI's missing `1 -`). The 33 pages also include the discussants' comments (Agresti & Coull, Casella, Corcoran & Mehta, Ghosh, Santner) and the authors' rejoinder, a good source of citable cautions for the method-selection page.

### 3.2 Two proportions

**Old A4: Miettinen & Nurminen (1985), Stat. Med. 4, 213-226** (`miettinen1985.pdf`). Read: Method+tables. **Done.** Variance carries S/(S-1); Examples 3 and 4 reproduce. Appendix I's closed-form cubic is what our exact methods use for the restricted maximum-likelihood estimate.

**Old A6: Agresti & Caffo (2000), Am. Stat. 54, 280-288** (`agresti2000.pdf`). Read: Method+tables. **Done.** Adds "one success and one failure per sample" (variance divided by n+2); the paper's no-data example gives [-1, 1].

**Old A9: Fagerland, Lydersen & Laake (2011), SMMR 24, 224-254** (`fagerland2011.pdf`). Read: Full. **Done.** Table 3 (7/34 vs 1/34) reproduces for Wald, Agresti-Caffo, Newcombe, Chan-Zhang and Agresti-Min. Its "Miettinen-Nurminen" row is the Mee interval (documented). Its section 4.2.5 is the definition we implemented for the three exact methods, and its Berger-Boos description is the natural next feature.

**Old B: Hauck & Anderson (1986), Am. Stat. 40, 318-322** (`hauck1986.pdf`). Read: Full (5 pages). **Done.** Definition confirmed (N-1 variances plus 1/(2 min n)). The paper has no numeric table, so the check is definitional.

**Old B: Brown & Li (2005), J. Stat. Plan. Inference 130, 359-375** (`brown2005.pdf`). Read: Method. **Done, with one open question.** Eq. (6), the Jeffreys-estimate interval, is what `brown-li` computes. The paper's separate "recentered" interval (eq. 8, with a t quantile on m+n-2 degrees of freedom and a truncated common-rate estimate) is **not implemented** because the truncation is defined for the hypothesised difference, so a closed form needs a guess. The "2/3 Miettinen-Nurminen + 1/3 Brown-Li" blend is **not in this paper**, so its attribution to Laud & Dane should be sourced separately.

**Old B: Chan & Zhang (1999), Biometrics 55, 1202-1209** (`chan1999.pdf`); **Agresti & Min (2001), Biometrics 57, 963-971** (`agresti2001.pdf`); **Santner & Snell (1980), JASA 75, 386-394** (`santner1980.pdf`). Read: Method+tables. **Done.** These are the three exact unconditional methods now implemented. Agresti-Min's own text also confirms our hull rule ("the confidence interval is defined by the minimum and maximum value" because the accepted set need not be an interval).

**Old B: Wang (2010), *On construction of the smallest one-sided confidence interval for the difference of two proportions*, Ann. Stat. 38, 1227-1243** (`document2.pdf`). Read: Abstract+skim (Table 1 only). **P2.** Gives an exact lower limit for p1-p0 built from an ordered partition of the sample space, with a worked table for n=4, m=1 (e.g. lower limits -0.095, -0.345, -0.562 for (4,0), (3,0), (2,0)). Useful if we add exact **one-sided** difference bounds (non-inferiority work), where it is the benchmark.

**Extra: Sampson & Gail (2020), SMMR, *Confidence intervals for the difference between two relative risks*** (`sampson2020.pdf`). Read: Abstract+skim. **P3.** Score and likelihood intervals for p1/p0 - p2/p0 (e.g. comparing two vaccine efficacies against one control). A natural sequel to the ratio intervals but outside the current scope; it has an R package, `DiffRelRisk`, as an oracle.

---

## 4. Recent list: single-proportion intervals and planning (R1 to R28)

### Methods we could add

**R22: Andersson (2024), *A Note on Confidence Intervals for a Binomial p: Andersson-Nerman vs. Wilson*, Stat 13, e70027** (`Stat - 2024 - Andersson - ...pdf`). Read: Full. **P1: the one you asked about first.**
- **The interval is fully specified and closed-form:** centre p^ + (1/2) z^2 (1-2p^)/n, half-width z n^(-1/2) [p^(1-p^) + (1/4) z^2 (1-2p^)^2 / n]^(1/2). It equals Wald when p^ = 1/2 and stays inside [0, 1] when n > z^2.
- **What it gives us:** a theorem that its coverage **always equals or exceeds Wilson's** (Theorem 3.1), an exact coverage formula, and asymptotic coverage and length expansions.
- **Checked:** the paper's exact expected length at n=40, p=0.5, alpha=0.05 is 0.3063; my transcription gives 0.3063 (Wilson 0.2926). Coverage of AN is at least Wilson's at all 297 (n, p) grid points I tried (n = 10, 25, 60). Boundary rows: x=0, n=20 gives [0, 0.192]; x=1, n=29 gives [0.0055, 0.187].
- **Caveat:** longer than Wilson (by construction), so it is the cautious choice, not the sharp one.

**R27: Guan (2012), *A generalized score confidence interval for a binomial proportion*, JSPI 142, 785-793** (`guan2012.pdf`). Read: Method+tables. **P1.**
- Closed form: centre (X + z^2/2)/(n + z^2), half-width z/(n + z^2) sqrt(X(n-X)/n + a z^2); a = 1/4 is Wilson, and he recommends **a = 0.3** for 90, 95 and 99%. Gives the exact coverage identity (Theorem 1) and shows that a = 1/4 (Wilson) always has a downward coverage spike near 0 and 1; to avoid it a must be at least about 0.2976 at 95% (his a_n), which he rounds to 0.3.
- Also defines the **Blyth-Still Wald (WBS)**, p^ +/- [z sqrt(p^q^) / sqrt(n - z^2 - 2z/sqrt(n) - 1/n) + 1/(2n)] (his eq. 3), and the continuity-corrected score. I checked WBS against Vollset: it gives 0.0036-0.9964 at n=10, x=5, the printed values. So adding `guan` and `wald-bs` is a few lines each, with Vollset's WBS row as an oracle.
- **Correction to our notes:** MISSING_METHODS.md called Guan (2012) a "modified Wilson"; its title is as above.

**R1: Konietschke & Brunner (2026), *Beyond exact and asymptotic: optimization-based tuning of confidence intervals for proportions*, Statistical Papers 67:115** (`s00362-026-01892-1.pdf`). Read: Method+tables. **P1.**
- Generalises Reiczigel's level adjustment: pick the quantile gamma to minimise a risk functional of the exact coverage curve (squared deviation `L2`, or average-coverage deviation `ACD`). Works for Wilson, Agresti-Coull, logit and Clopper-Pearson.
- **Checked:** the paper's Table 2 (n=10, all x). Tuning Wilson's z so that its mean coverage is 0.95 gives z = 1.9202 and reproduces the printed `ACD` column for x = 0, 1, 2, 3, 5 exactly (0.269, 0.397, 0.504, 0.598, 0.760). So a generic `tune="acd"` wrapper is easy and has a golden table (all four families, two criteria, x = 0..10).
- Our `coverage-adjusted` (Thulin) is closely related (a mean-coverage correction of Clopper-Pearson); I have not compared the two numerically. Their conclusions: tuning makes CP behave like mid-p while keeping minimum coverage stable.

**R28: Reiczigel (2003), *Confidence intervals for the binomial parameter: some new considerations*, Stat. Med. 22, 611-621** (`reiczigel2003.pdf`). Read: Abstract+skim. **P2.** The origin of the level-adjustment idea in R1 (and of Thulin's correction). Worth reading before implementing R1, because the paper's own tables give a second check.

**R5 and R25: Wang et al. (2025), *Fast algorithms of computing admissible intervals...*, J. Appl. Stat. 52, 687-701** (`CJAS_52_2392105.pdf`) and **Wang (2014), *An iterative construction of confidence intervals for a proportion*, Statistica Sinica 24, 1389-1410** (`A24n317.pdf`). Read: Method+tables. **P1 (large, but well specified and well tested).**
- **What they are:** the "squeeze one limit at a time" construction of an **admissible** exact interval (cannot be shortened without losing 1-alpha coverage), and the 2025 shortcut that makes it fast for large n (the infimum coverage needs only a very small finite set of points). Wang's recommended interval is the **refined Clopper-Pearson**.
- **Golden data (printed):** Wang 2014 Table 1 for n=8, 95% (the admissible interval built in the order x = 0, 1, ...; one built in a different order; the refined Clopper-Pearson interval; and Blyth-Still-Casella; every x); Wang 2025 examples: n=1000, x=500 gives [0.4689, 0.5301] (versus CP [0.4685, 0.5315]), x=230 for COVID heart-failure data gives [0.0806, 0.1035], plus hypergeometric (M, N) and Poisson examples ([0, 3.4539] at x=0; [938.9730, 1063.1255] at x=1000).
- **Checked:** our `bsc` agrees with Wang's printed Blyth-Still-Casella column for n=8 to about 1e-4 (all nine rows; four 4-digit cells differ by one unit in the last place, consistent with StatXact rounding).
- **Oracle:** the `ExactCIone` CRAN package (R53, Section 7). This is the single biggest "missing exact method" we can now close.

**R26: Schilling & Doi (2014), *A coverage probability approach to finding an optimal binomial confidence procedure*, Am. Stat. 68, 133-145** (`schilling2014.pdf`). Read: Method. **P2.**
- **The LCO (length/coverage optimal) procedure is a complete algorithm** (Steps 1 to 3 over acceptance curves). It equals Sterne's interval when Sterne's has no gaps and repairs the gaps otherwise (gaps occur for some x in about 40% of the 300 cases with n <= 100). Our `sterne` method takes the hull of the accepted set, which is *not* LCO.
- Shows a concrete failure of Crow's interval (n=20, 95%: x=9, 10, 11 give (0.222, 0.707), (0.293, 0.707), (0.293, 0.778)) and of Blyth-Still coverage (n=12, 90%: Blyth-Still-Casella fails to cover nearly twice as often as LCO at p about 0.184).
- **Golden data:** Table 1 (n=20: average length, minimum and mean coverage and "deficit" of Wald, adjusted Wald, Jeffreys, mid-P, Wilson, and the mean-coverage-adjusted LCO) and Table 2. The full LCO tables for n <= 100 were posted on a website that I could not reach, so the oracle for a new implementation is the algorithm plus the n=20 table.
- **Caveat:** LCO intervals have small monotonicity-in-n violations (up to 0.013), documented in the paper.

**R4: Yang, Kang, Puza (2023), *Improved confidence estimation for the binomial proportion...*, J. Biopharm. Stat.** (`Improved-confidence-estimation-...pdf`). Read: Method+tables. **P2.**
- **Tail-function (TF) framework:** every exact interval is described by its tail function; the "prior expected width" (PEW) = sum over x of width(x) times the prior predictive probability of x scores intervals under a Beta prior, and an optimal TF interval minimises it.
- **Checked:** PEW for Clopper-Pearson, Blaker, modified Wilson, mid-P, Jeffreys and Agresti-Coull at n=20, Beta(1,1) (90% and 95%): all 12 values reproduce with our methods (e.g. CP 0.317/0.366). Table 3's 16/17 intervals also reproduce for CP [0.713, 0.999], Blaker [0.718, 0.997], modified Wilson [0.730, 0.997], mid-P [0.742, 0.997] and Agresti-Coull [0.711, 1.000].
- **Use:** PEW is a ready-made extra criterion for `bk.compare`/`recommend` (cheap, with a verified table). The optimal-TF construction itself needs its Appendix E procedure, so that part is P2.

**R9: Hofer & Held (2022), *Comparing confidence intervals for a binomial proportion with the interval score*, arXiv 2207.03199** (`2207.03199v1.pdf`). Read: Abstract+skim. **P2.** The interval score (width plus a penalty proportional to how far the truth lies outside, scaled by 2/alpha) is a *proper* scoring rule; the expected score, integrated over p on a uniform or variance-stabilised scale, ranks 11 intervals (under uniform weighting it prefers Wilson or uniform-prior Bayesian; with weight on extreme p, Jeffreys). Cheap to add as a criterion beside PEW; their Table 1 (COVID self-test study, 95% intervals) gives example values.

**R2: Cho, Luo, Gao (2025), *Robust confidence intervals for a binomial proportion: local optimality and adaptivity*, arXiv 2509.05568** (`2509.05568v2.pdf`). Read: Abstract+skim (85 pages; theory-heavy). **P3 (context).**
- **Setting:** n i.i.d. draws from (1 - eps) Binomial(m, p) + eps Q, i.e. a fraction eps of the observations is corrupted arbitrarily (Huber contamination). The paper derives the **local-minimax rate of the shortest valid interval** when eps is unknown, shows the "adaptation cost" of not knowing the data quality, and builds an interval from robust hypothesis tests with a monotonisation step (boundary-respecting, valid coverage). It extends to Poisson data, and for an Erdos-Renyi model with node contamination it proves adaptation to unknown contamination is impossible.
- **Why it is only P3 for us:** the data structure is a *vector of counts*, not our (x, n) pair, so it does not fit the current API without a new input type. Its value now is conceptual: a rigorous statement that label noise in an evaluation set costs a provable amount of interval width, which supports a caution in the LLM-evaluation pages. The paper's algorithm for the endpoints is not something I verified.

**R6: Rivera Cortez & Sotres-Ramos (2026), *A new strategy for calculating confidence intervals for the binomial parameter*, Far East J. Math. Educ. 28, 93-113** (`FJME-4536.pdf`). Read: Method+tables. **P3.**
- Two ideas: a saddlepoint (Lugannani-Rice) version of the PD(1/2) interval, and a **monotonicity-corrected Blaker interval** for small n (Table 2, 95%).
- **Checked:** our Blaker agrees with Table 2 to within 0.001 in every entry I tested (n = 1 to 7, 21, 22, 41, 61, 62, 65; the differences are one unit in the third decimal, consistent with truncation in the table). Two entries (n=63 and 64, x=0: 0.041 and 0.038) cannot be right for a 95% exact interval (they sit below the one-sided limit 0.057) and look like a table layout error.
- Lower-tier journal; the PD(1/2) saddlepoint modification has no verification beyond the paper's own plots, so I would not implement it.

**R8: Antwi, Boateng, Maposa (2025), *Adaptive Bayesian interval estimation for rare binomial events: a variance-blending calibration framework*, Mathematics 13, 3988** (`mathematics-13-03988-v2.pdf`). Read: Method. **Skip.** The interval is a logit-scale Jeffreys interval whose width is multiplied by a blended standard error (sample variance plus a gamma term plus the squared Wilson margin), with the credible level chosen by **Monte Carlo (6,000 trials) and overridden to a fixed 0.985 when a 500-trial check fails**. That is not reproducible without the authors' random streams, has no coverage guarantee, and the terms are added with no derivation. Compare with McGrath & Burke (R23) and Jeffreys/Wilson instead.

**R17: Willink (2023), *Confidence limits for a proportion: a method of alternative moments for improving symmetry of coverage*, preprint (Zenodo; submitted to Stat. Med.)** (`zenodo_binomialproportion.pdf`). Read: Method+tables. **P2.**
- One-sided-accuracy modification of Wilson (matches the first and third moments); explicit limits `L_M3`, `U_M3` (eqs 9-10) via a quadratic. Unrefereed.
- **Checked:** Tables 1-2 (one-sided 99% limits for six (n, x) pairs) for the **traditional (Wald), Wilson, Agresti-Coull and Jeffreys-Perks** columns: all 48 cells reproduce. The M3 columns need the intermediate limit `L0` defined earlier in the paper; I have not transcribed it. The author himself notes that for the **two-sided** question "the Wilson interval performs as well", so this matters only for one-sided analyses.

**R14: Mattner (2025), *Teachable normal approximations to binomial and related probabilities or confidence bounds*, arXiv 2503.20852** (`2503.20852v2.pdf`). Read: Method (Theorem 4.1). **P3 (docs).**
- Theorem 4.1 gives an explicit closed-form **valid bound on the Clopper-Pearson limits**: p_upper(x) < p^ + z/sqrt(n) sqrt(p^q^ + (1+z^2/9)/n) + (1+z^2/3)/n.
- **Checked:** no violations in 12,972 (n, x, level) combinations (n up to 1000, four levels); tightness example n=50, x=10: CP 0.3372 versus bound 0.366. Useful for "understand it" pages and back-of-envelope sample planning; also gives the closed form p(0) = 3.777/n at 95%.

**R15: Coppola & Mazo (2025), *On training-conditional conformal prediction and binomial proportion confidence intervals*, TMLR** (`2502.07497v1.pdf`). Read: Abstract+skim. **P3 (documentation).** Shows that training-conditional conformal prediction does **not** give valid safety guarantees for a Bernoulli probability and that Clopper-Pearson-type bounds are the right tool. Directly useful for the LLM/ML-evaluation use-case page ("why not conformal for a pass rate?").

**R18: Bu & Sun (2024), *Clopper-Pearson algorithms for efficient statistical model checking estimation*, IEEE Trans. Softw. Eng. 50, 1726-1747** (`Clopper-Pearson-Algorithms-...pdf`). Read: Method+tables. **P1 (planning).**
- Replaces the Okamoto sample size with the **smallest n whose worst-case Clopper-Pearson interval has length <= 2*eps** (Algorithm 1 and 2, binary search plus a five-point shortcut for the worst case over x).
- **Checked:** Okamoto bound ceil(ln(2/delta)/(2 eps^2)) and the CP sample sizes for (eps, delta) = (0.1, 0.1): 150 / 76; (0.05, 0.05): 738 / 402; (0.05, 0.01): 1060 / 680; (0.01, 0.05): 18445 / 9701; (0.01, 0.01): 26492 / 16684. **All ten numbers reproduce, and the worst case does not become feasible again at larger n** (I checked the next 300 values).
- **Gap it exposes:** our `bk.sample_size` evaluates width at x close to p0*n, not the worst case over all x. A `criterion="worst"` option plus the Okamoto bound, with this table as golden data, is a small, clean addition. Also the sequential variant ("adaptive") for stopping rules.

**R23: McGrath & Burke (2024), *Binomial confidence intervals for rare events: importance of defining margin of error relative to magnitude of proportion*, Am. Stat. 78, 437-449** (`Binomial Confidence Intervals for Rare Events ...pdf`). Read: Method+tables. **P1 (planning).**
- Not a new interval: an evaluation framework with a **relative margin of error eps_R = eps/p**, sample-size formulas for Wald, Clopper-Pearson, Wilson and Agresti-Coull (appendix A), recommended eps_R in [0.1, 0.5], and tables of sample sizes (Table 1: eps_R = 0.4, p* from 1e-1 to 1e-6; Tables 10-11: final sizes that **account for coverage being non-monotone in n**).
- **Use:** add `relative_margin=` to the planning functions and test against Tables 1, 10 and 11. For the rare-event docs: with eps_R = 0.4 the Wilson/Wald/Agresti-Coull sizes are similar and Clopper-Pearson needs about 40% more.
- Replaces my earlier note that "McGrath-Burke is a method we cannot implement": it is a planning rule, not an interval.

**R24: Garthwaite, Elfadaly & Moustafa (2026), *Locally correct confidence intervals for discrete sampling distributions*, Statistica Neerlandica 80, e70034** (`Statistica Neerlandica - 2026 - Garthwaite - ...pdf`; the other file, `Locally correct confidence intervals ... .pdf`, is an image-only copy of the same paper). Read: Abstract+skim. **P2.**
- Generalises the 2024 OLC method (which we verified against 540 limits) from the binomial to **Poisson, negative binomial, geometric and hypergeometric** sampling (the "LAC" method), with a worked Poisson example and a logit-of-p example. For us this opens Poisson rate intervals (rare-event counts) and hypergeometric intervals (finite-population audits) with the same quality bar; the paper's examples are the tests.

**R19: Sungboonchoo & Paichit (2023), *Comparison of methods on asymptotic and exact confidence intervals for a binomial proportion*, JASET 22(3) (Thai; English abstract)** (`_Edited_03_05_KC-251337_DOI.pdf`). Read: Abstract+skim. **Skip (low value).** A 10,000-replication Monte Carlo at fixed (n, p) comparing Wald, Wilson, Agresti-Coull and two other intervals; concludes Wilson is best, which every better-designed study already shows. The body is in Thai. Cite only as an example of a recent applied comparison.

**R13 and R12: Hall et al. (2026), *Inference about a binomial proportion under privacy protection*, IJSS 26, 65-82** (`65-82_88827.pdf`) and **Kao & Reiter (2025), *Interval estimation for binomial proportions under differential privacy*, arXiv 2511.02227** (`2511.02227v3.pdf`). Read: Abstract+skim. **P2 (a new use case).**
- Kao & Reiter: given a differentially private proportion (Laplace or discrete-Gaussian noise), they build **DP Wald and Wilson intervals, Bayesian credible intervals that "denoise" the released value, and an exact CP-motivated interval**; the Bayesian one is recommended because the others can leave [0, 1] or under-cover when noise is large. Supplement tables S1-S3 hold coverage and length.
- Hall et al.: the same problem for noise-added, plug-in-synthetic and posterior-synthetic releases, plus multiple imputation.
- A coherent "release statistics under privacy" page and an `interval_dp(...)` function would be new in the Python ecosystem; formulas are in sections 3-4 of Kao & Reiter.

**R16: Biggerstaff & Hepworth (2026), *Confidence intervals for a proportion estimated from pooled samples based on Firth's corrected score*, Biometrical J.** (`Biometrical J - 2026 - Biggerstaff - ...pdf`). Read: Abstract+discussion. **P2 (niche, well-defined).** Group-testing prevalence intervals for equal or unequal pool sizes. For a single pool size it **reduces to a skewness-corrected Wilson interval** (Gart's correction), connecting to Willink (R17). Needs the paper's formulas; includes West Nile virus and yellow fever examples as tests.

**R20: DiCiccio, Ritzwoller, Romano, Shaikh (2022), *Confidence intervals for seroprevalence*, Stat. Sci. 37, 306-321** (`21-STS844.pdf`) and **R21: Cai, Ioannidis, Bendavid et al. (2023), *Exact inference for disease prevalence based on a test with unknown specificity and sensitivity*, J. Appl. Stat. 50, 2599-2623** (`CJAS_50_2019687.pdf`). Read: Abstract+skim. **P2 (new problem, high practical value).**
- Both address **prevalence when the test itself has uncertain sensitivity and specificity** (three binomials: sample positives, specificity validation, sensitivity validation). DiCiccio et al. document erratic Wald and bootstrap coverage and give test-inversion intervals (approximate and finite-sample valid); Cai et al. give exact intervals and reanalyse the Santa Clara study. Both give tables and real-data examples to test against. Our diagnostic use-case page currently has nothing for this.

**R3, R7, R10, R11:** see Section 2 (not downloaded).

---

## 5. Recent list: sequential, anytime-valid and A/B (R29 to R38)

**R29: Kilian, Cortinovis, Caron (2026), *Asymptotically log-optimal Bayes-assisted confidence sequences for bounded means*, arXiv 2605.07964** (`2605.07964v2.pdf`). Read: Abstract+skim. **P3.** A Bayesian working model picks, at each step, the valid martingale update that maximises predictive expected log-growth; validity holds even if the prior is wrong. Experiments include **LLM-evaluation best-arm identification**. For a Bernoulli stream the working model is Beta-Bernoulli, which our mixture confidence sequence already approximates; keep as a reference for the LLM-eval tutorial rather than implementing.

**R30: Cortinovis, Kilian, Caron (2026), *Confidence sequences with informative, bounded-influence priors*, EJS 20, 4727-4762** (`26-EJS2575.pdf`). Read: Abstract. **Skip for now.** Gaussian observations with known variance only (heavy-tailed priors, extended Ville inequality); not the Bernoulli setting.

**R31: Shekhar & Ramdas (2023/24), *On the near-optimality of betting confidence sets for bounded means*, arXiv 2310.01547** (`2310.01547v2.pdf`). Read: Abstract+skim. **P3 (citation).** Proves the betting CI/CS has a smaller limiting width than empirical-Bernstein CIs and matches the fundamental limit up to a log term and constant. This is the rigorous citation for what our `docs/methods/betting.md` currently asserts empirically.

**R32: Chugg & Ramdas (2025), *Closed-form empirical Bernstein confidence sequences for scalars and matrices*, arXiv 2512.21300** (`2512.21300v1.pdf`). Read: Method. **P2.** Theorem 3.3 is an **explicit closed-form variance-adaptive confidence sequence**: C_t = X-bar_t +/- W_t with W_t = (2/t) sqrt(U_t (l_alpha + (1/2) log(2 U_t))), U_t = 1/(2 kappa^2) + sum psi_E(|X_i - X-hat_i|), l_alpha = log((kappa Z / alpha)/(1 - exp(-U_t/4))), valid from a stated start time t0. It is centred on the *unweighted* mean and tighter than the Waudby-Smith-Ramdas closed form for t above about 1000. No printed table, but validity is checkable by simulation (time-uniform error <= alpha). The paper also prints the WSR closed form (eq. 1.6) and the Howard et al. closed form (eq. 1.7), which are alternatives for `cibetseq`.

**R34: Ryu & Bhatt (2022-24), *On confidence sequences for bounded random processes via universal gambling strategies*, IEEE Trans. Inf. Theory** (`2207.12382v3.pdf`). Read: Abstract+skim. **P3.** Replaces Cover's universal-portfolio mixture with a "mixture of lower bounds" that costs O(1) per round. Relevant only as a speed option for `cibetseq`, whose hedged-betting grid is the slow part.

**R36: Maharaj, Sinha, Arbour, Waudby-Smith et al. (2023), *Anytime-valid confidence sequences in an enterprise A/B testing platform*, WWW '23 Companion** (`3543873.3584635.pdf`). Read: Method. **P1 for the A/B tutorial, blocked on R33.**
- Gives closed-form **asymptotic confidence sequences for the average treatment effect** (eq. 1: running means and standard deviations in the two arms, scaled by a radius r(t, rho, alpha)), a **sample-size ("hypothesised sample size") calculator** (eq. 2, a root-finding problem), and a **lift** sequence by taking logs and union bounds (eq. 3), tested on thousands of real experiments.
- The radius r(t, rho, alpha) and the choice of rho come from the Waudby-Smith et al. paper (R33), which I do not have, and the extracted text of eq. 1 is garbled, so I would not implement from this paper alone. For Bernoulli arms the standard deviations are p^(1-p^), so it applies directly once R33 is in hand.

**R35: Hu, Zheng, Alanazi (2025), *Sequential confidence intervals for comparing two proportions with applications in A/B testing*, Mathematics 13, 161** (`mathematics-13-00161-v2.pdf`). Read: Abstract+skim. **P3.** Purely sequential fixed-width procedures for the difference of log success probabilities and log odds ratios, with two real examples (mobile-game retention; online advertising). A stopping-rule design, not an interval; useful as a worked example for the A/B tutorial.

**R37: Markov (2026), *A sequential decision framework for Bayesian A/B tests...*, Inf. Technol. Comput. Eng. 23(2), 55-66** (`ІТКІ_23_2_2026_...pdf`). Read: Abstract+skim. **P3 (low).** A conceptual framework ("update, check threshold, check interval, weigh cost of continuing") with engineering case studies; no new interval or table. Useful only to cite as an example of the decision-theoretic stopping view.

**R38: Marchesin & Silvello (2025), *Credible intervals for knowledge graph accuracy estimation*, SIGMOD / Proc. ACM Manag. Data 3(3), 142** (`3725279.pdf`). Read: Abstract+skim. **P2 (use-case).** Argues for Bayesian credible intervals (with an adaptive HPD algorithm, "aHPD") over frequentist intervals when auditing the accuracy of a knowledge graph by sampling triples. This is the same estimation problem as scoring an LLM or a dataset by sampling; supports our LLM-evaluation framing and our HPD tools, and has the results for Wilson versus Jeffreys versus HPD intervals on real KGs as a comparison.

---

## 6. Recent list: two-proportion, ratio and paired intervals (R39 to R51)

**R39: Cao, Wang, Xie (2025), *An optimal exact confidence interval for the difference of two independent binomial proportions*, SMMR 34, 98-110** (`cao-et-al-2024-...pdf`). Read: Method+tables. **P2.**
- Builds an **optimal exact interval from the "most probable" statistic with the h-function method**, and compares it with Agresti-Min, Wang's method, a fiducial interval and the hybrid score on infimum coverage and total interval length; Tables 5 and 6 print the 95% intervals for (7, 1) of (18, 18) and (21, 15) of (23, 18) for all five.
- **Checked:** our Agresti-Min gives [0.0619, 0.5882] and [-0.1461, 0.3305]; the paper prints [0.0619, 0.5882] and [-0.1462, 0.3305]. (Two more independent confirmations of the exact unconditional implementation.) The most-probable interval and the fiducial interval are the new objects; both have printed values for these two tables as oracles. They also say Rcpp code exists but is not public.

**R40: Peer & Azriel (2024), *Optimal confidence interval for the difference between proportions*, Statistics and Computing 34:177** (`Optimal-confidence-interval-for-the-difference-between-proportions.pdf`). Read: Method. **Skip (for now).**
- Shows Blyth-Still's local optimisation **fails** in the two-sample case and solves a global mixed-integer program with Gurobi, feasible only for n, m <= 15; improvement over the best competitor is 1.5-5% in length. Tables of the "Full3" interval are in an Excel file behind a SharePoint link (not offline).
- Useful for us in two ways: (i) their description of Agresti-Min says the accepted set "is not necessarily an interval" and the interval is its minimum and maximum, which is exactly our hull rule; (ii) a coverage-versus-length benchmark for small samples.

**R41: Zielinski (2022), *A new exact confidence interval for the difference of two binomial proportions*, REVSTAT 18(4)** (`ANewExactConfidenceInterval.pdf`). Read: Method+tables. **Skip as an "exact" method.** The interval integrates the nuisance parameter uniformly over its range (Table 1: n1 = n2 = 10; Table 2: n1 = 50, n2 = 10). Computing coverage directly from the printed Table 1 gives **0.928 near theta1 = 0.48, theta2 = 0.51** for a nominal 95%, so its guarantee holds on average over theta1, not for every (theta1, theta2). Pinned in `tests/test_twoprop_exact.py`.

**R42: Andersson (2025), *Confidence interval construction for the difference of two binomial parameters*, Comm. Stat. Theory Methods** (`Confidence interval construction for the difference of two binomial parameters.pdf`). Read: Full. **P2.**
- The two-sample Andersson-Nerman interval, closed form (eq. 11): d + z^2 K^/2 +/- z sqrt(V^ + z^2 K^2/4), with K^ = [p1 q1 (1-2 p1)/n1^2 - p2 q2 (1-2 p2)/n2^2] / V^ and V^ the Wald variance; K^ = 0 when both proportions are 0 or 1. Compared only against Wald and Agresti-Caffo.
- **The author is candid that it is not a clear winner:** at p2 = 0.1 and small p1 its coverage is below Wald's. So: easy to implement, and a fair addition as an *experimental* method, but not a recommendation. No printed numeric table (only coverage plots), so verification would be by our own exact coverage.

**R43: Wu & Vos (2025), *Confidence intervals for two proportions: a generalized estimation and information assessment*, Mathematics 14, 45** (`mathematics-14-00045.pdf`). Read: Abstract+skim. **P3.** Profile-score "z-standard" intervals for rate difference, ratio and odds ratio, found with polynomial roots, plus degrees-of-freedom and small-sample corrections; evaluates coverage and endpoints against other intervals in Table 2. The closed form via `polyroot` suggests a fast alternative to our root-finding score intervals; worth a look once the ratio intervals are on the roadmap.

**R44: Mohammed (2026), *The elliptically optimal confidence interval: a bivariate extension of Wilson's score method*, arXiv 2609.10865** (`2609.10865v1.pdf`). Read: Abstract+skim. **P2, needs independent verification first.** A single-author (independent researcher) preprint defining the interval for p1 - p2 as the range of the difference over the joint-normal ellipse, with **explicit bounds in six cases** and an exact coverage-excess formula 2[Phi(zR) - Phi(z)]. The claims (never under-covers under the normal approximation; over-covers when both proportions are extreme) are checkable by exact enumeration, which I would do before adopting it.

**R45 and R46: Hawila & Berg (2023), *Exact-corrected confidence interval for risk difference in noninferiority binomial trials*, Biometrics 79, 1133-1144** (`biometrics_79_2_1133.pdf`) and **Martin Andres & Herranz Tejedor (2024), *Comment on...*, arXiv 2404.08352** (`2404.08352v1.pdf`). Read: Abstract+skim. **Skip. This answers the question I left open.** The comment shows the proposed interval is **asymptotic, not exact**; its statistic is **not monotone in delta**; and the intervals can be incoherent (a delta inside the 90% interval but outside the 95% one). Do not implement it as an exact method.

**R48: Erazo, Goldsman, Mei (2022-23), *Cost-efficient fixed-width confidence intervals for the difference of two Bernoulli proportions*, J. Simulation** (`2207.01400v2.pdf`). Read: Abstract+skim. **P3.** Two-stage, sequential-batches and look-ahead designs that deliver a pre-set half-width at least cost (up to 50% saving for two-stage, 15% sequential) with unequal observation costs; a brand-name versus generic drug case study. Planning-layer material (sample allocation), not an interval.

**R51: Roldan-Nofuentes, Sheth, Vera (2024), *Hypothesis test to compare two paired binomial proportions: assessment of 24 methods*, Mathematics 12, 190** (`mathematics-12-00190-v2.pdf`; `-v2-1.pdf` is an identical duplicate). Read: Abstract+skim. **P2 (a missing capability).** Reviews and compares 24 tests (McNemar and conditional/unconditional alternatives; Wald, likelihood-ratio and two association-measure tests are recommended at any sample size), with a coronary-disease diagnosis example. **We have nothing for paired data**, and "compare two models on the same test set" (the standard LLM-evaluation question) is exactly that case. A paired-difference interval and McNemar-family tests would be the highest-value addition from this group, with R50 (not downloaded) as the exact interval.

---

## 7. Recent list: software manuals (R52 to R56)

| # | Package (file) | Read | What it gives us |
|---|---|---|---|
| R52 | **binomCI** 1.3, Tsagris (`binomCI.pdf`) | Manual | The 12 single-proportion intervals we already cover (Jeffreys, Wald, Wald-cc, Wald-BS, Agresti-Coull (fixed at 95%), Wilson, score, score-cc, logit, logit-cc, arcsine, exact). Useful as an extra oracle: it documents the Wald-BS formula (matches Guan eq. 3), the zero-count conventions (Wald at p^=0 gives (0, 1 - exp(log(alpha/2)/n))), and a Wilson fix for x=1 and n-x=1 taken from `Hmisc`. Its reference list also names sources we lack: Somerville & Brown (2013) exact likelihood-ratio and score intervals, Sauro & Lewis (2005), Ranucci (2009). **P3.** |
| R53 | **ExactCIone** 1.0.5, Yu, Wang, Zhang (`ExactCIone.pdf`) | Manual | `WbinoCI` (admissible exact binomial), one-sided versions, hypergeometric (M and N) and Poisson. **The oracle for implementing Wang's admissible interval (R5, R25).** The manual's examples (`WbinoCI(x=2, n=5)`) have no printed output, so run it in R to get reference values. Note the manual cites Wang (2015, Biometrics) for the hypergeometric intervals; Crossref gives that DOI as the relative risk / odds ratio paper, so verify the attribution before citing. **P1 (as oracle).** |
| R55 | **CIfinder** 2.0.0, Zhang et al. (`CIfinder.pdf`) | Manual | Intervals for **PPV and NPV**: in case-control designs via a ratio of two binomials (Gart-Nam, Walter, MOVER-J of Laud, Fieller, bootstrap) or direct methods (Pepe, Zhou, delta); in prospective studies via Clopper-Pearson, Wald, Wilson, Agresti-Coull and Beta. We have no predictive-value intervals; this is the diagnostic-accuracy gap. **P2.** |
| R56 | **PropTestR** 1.0.0, Rajendran & Aaradhana (`PropTestR.pdf`) | Manual | A new two-proportion competitor built on `DescTools` and `ratesci`. Its `proportion_ci` offers exactly the difference methods we already have (ac, wald, waldcc, score, scorecc, mn, mee, blj, jeffreys, ha, hal, jp): **interval parity.** What it has that we do not: **paired** comparisons (McNemar, exact), **stratified** analysis, **effect measures** (risk ratio and odds ratio with intervals), **equivalence/TOST** and **Farrington-Manning non-inferiority** tests, a unified `compare_2prop` and publication-ready output. **P2 (roadmap).** |
| R54 | cicalc | not downloaded | See Section 2 |

---

## 8. What I would do next, ranked

Each item has its verification data already identified above. Effort is a rough number of working sessions.

| # | Item | Sources | Verified against | Effort |
|--:|---|---|---|---|
| 1 | **Andersson-Nerman** (one sample), then optionally the two-sample version | R22, R42 | expected length 0.3063; dominance over Wilson; (two-sample: our own exact coverage) | small |
| 2 | **Guan generalized score (a = 0.3)** and **Blyth-Still Wald (`wald-bs`)** | R27, Vollset | Vollset's WBS row; Guan's coverage theorem | small |
| 3 | **Tuned/level-adjusted intervals** (`tune="l2"/"acd"` for Wilson, Agresti-Coull, logit, CP) | R1, R28 | Table 2 of R1 (n=10, all x, four families, two criteria) | small to medium |
| 4 | **Planning additions:** worst-case Clopper-Pearson width criterion, Okamoto bound, relative-margin sample size | R18, R23 | Bu & Sun Table II (10 numbers, already reproduced), McGrath-Burke Tables 1, 10, 11 | small |
| 5 | **Criteria:** prior expected width and the interval score added to `compare`/`recommend` | R4, R9 | PEW tables (12 values reproduce), interval-score Table 1 | small |
| 6 | **Admissible exact interval** (Wang's refined CP; squeeze-one-at-a-time with the fast infimum-coverage shortcut) | R5, R25, ExactCIone | Wang 2014 Table 1 (n=8); n=1000, x=500 example; R oracle | medium to large |
| 7 | **LCO** (Schilling-Doi) | R26 | n=20 table; Crow and Blyth-Still counterexamples | medium (the algorithm is clear; no oracle tables offline) |
| 8 | **Paired data:** McNemar-family tests and a paired-difference interval | R51 (+ R50 if you get it) | the paper's real example and simulations | medium |
| 9 | **Two-proportion feature parity with PropTestR:** risk ratio and odds ratio intervals, stratified, equivalence, Farrington-Manning | R56, R47, R49 | Miettinen-Nurminen's ratio examples (already in the 1985 paper we read) | medium to large |
| 10 | **Berger-Boos** option for the exact unconditional methods | Fagerland 2011, Chan & Zhang | Chan & Zhang's restricted-domain columns (gamma = 0.001) | small to medium |
| 11 | **Imperfect-test prevalence** | R20, R21 | Santa Clara data in R21 | medium |
| 12 | **PPV/NPV intervals** | R55 | package examples | small to medium |
| 13 | **Privacy-protected proportion intervals** | R12, R13 | supplementary tables of R12 | medium |
| 14 | **Closed-form empirical-Bernstein confidence sequence** and A/B asymptotic confidence sequence | R32, R36 (+ R33) | simulation for validity; no printed table | medium |
| 15 | **Pooled-testing (Firth) intervals** | R16 | the paper's two virus examples | medium |
| 16 | **Poisson/hypergeometric exact and locally correct intervals** | R24, R5, R53 | Wang's Poisson and hypergeometric examples; ExactCIone | medium |
| 17 | **Documentation-only fixes** | Pratt II, Mattner, Coppola, Anscombe, Shekhar-Ramdas | Pratt eq. (10.6); Theorem 4.1 (0 violations) | trivial |
| 18 | **Verify before adopting:** elliptically optimal interval (R44); Cao's most-probable and fiducial intervals (R39) | R44, R39 | exact enumeration; Tables 5 and 6 of R39 | medium each |

**Not recommended:** Antwi et al. (R8), Hawila & Berg (R45), Zieliński (R41), Peer & Azriel (R40; heavy and tiny gain), Sungboonchoo (R19).

## 9. Corrections to what we had written before

- **Pratt:** the closed form is the Paulson-Camp cube-root inversion (Pratt II, eq. 10.6), not the inversion of the Peizer-Pratt z1/z2. The method's numbers were right; its description was not.
- **Guan (2012)** is "A generalized score confidence interval", not a "modified Wilson" (also noted in `MISSING_METHODS.md`).
- **McGrath & Burke (2024)** is a planning/evaluation framework (relative margin of error), not an interval; it was filed under "methods not implemented".
- **Andersson-Nerman** and **Schilling-Doi LCO**: both are now fully specified in the papers you supplied and were wrongly listed as "primary text unavailable".
- **Wang (2014)** was listed as an "iterative" interval we could not describe; it is a complete construction of admissible exact intervals, and its recommended interval is the refined Clopper-Pearson.
- **Brown & Li:** the "2/3 MN + 1/3 Brown-Li" blend is not in their paper; only the Jeffreys-estimate interval and the recentered interval are.

## Appendix: file index (every PDF in `research/`)

| File | Entry |
|---|---|
| 21-STS844.pdf | R20 DiCiccio et al., seroprevalence |
| 2207.01400v2.pdf | R48 Erazo et al., fixed-width differences |
| 2207.03199v1.pdf | R9 Hofer & Held, interval score |
| 2207.12382v3.pdf | R34 Ryu & Bhatt, universal gambling CS |
| 2310.01547v2.pdf | R31 Shekhar & Ramdas, betting near-optimality |
| 2404.08352v1.pdf | R46 Martin Andres & Herranz Tejedor, comment on R45 |
| 2502.07497v1.pdf | R15 Coppola & Mazo, conformal vs binomial CIs |
| 2503.20852v2.pdf | R14 Mattner, teachable bounds |
| 2509.05568v2.pdf | R2 Cho et al., robust intervals |
| 2511.02227v3.pdf | R12 Kao & Reiter, differential privacy |
| 2512.21300v1.pdf | R32 Chugg & Ramdas, closed-form EB CS |
| 26-EJS2575.pdf | R30 Cortinovis et al., informative-prior CS |
| 2605.07964v2.pdf | R29 Kilian et al., Bayes-assisted CS |
| 2609.10865v1.pdf | R44 Mohammed, elliptically optimal interval |
| 3543873.3584635.pdf | R36 Maharaj et al., enterprise A/B CS |
| 3725279.pdf | R38 Marchesin & Silvello, KG credible intervals |
| 65-82_88827.pdf | R13 Hall et al., privacy |
| _Edited_03_05_KC-251337_DOI.pdf | R19 Sungboonchoo & Paichit |
| A24n317.pdf | R25 Wang (2014), Statistica Sinica |
| agresti2000.pdf | Old A6 Agresti & Caffo |
| agresti2001.pdf | Old B Agresti & Min |
| ANewExactConfidenceInterval.pdf | R41 Zielinski (2022) |
| anscombe1948.pdf | Old B Anscombe |
| binomCI.pdf | R52 binomCI manual |
| Binomial Confidence Intervals for Rare Events Importance of Defining Margin of Error Relative to Magnitude of Proportion.pdf | R23 McGrath & Burke |
| Biometrical J - 2026 - Biggerstaff - Confidence Intervals for a Proportion Estimated From Pooled Samples Based on Firth s.pdf | R16 Biggerstaff & Hepworth |
| biometrics_79_2_1133.pdf | R45 Hawila & Berg |
| blaker2000.pdf | Old B Blaker |
| brown2005.pdf | Old B Brown & Li |
| cao-et-al-2024-an-optimal-exact-confidence-interval-for-the-difference-of-two-independent-binomial-proportions.pdf | R39 Cao et al. |
| casella1986.pdf | Old B Casella |
| chan1999.pdf | Old B Chan & Zhang |
| CIfinder.pdf | R55 CIfinder manual |
| CJAS_50_2019687.pdf | R21 Cai et al., prevalence with unknown test accuracy |
| CJAS_52_2392105.pdf | R5 Wang et al., fast admissible algorithms |
| Clopper-Pearson-Algorithms-for-Efficient-Statistical-Model-Checking-Estimation.pdf | R18 Bu & Sun |
| Confidence interval construction for the difference of two binomial parameters.pdf | R42 Andersson (2025) |
| document.pdf | Old A7 Brown, Cai & DasGupta (2001) with discussion |
| document2.pdf | Old B Wang (2010), one-sided difference |
| ExactCIone.pdf | R53 ExactCIone manual |
| fagerland2011.pdf | Old A9 Fagerland et al. |
| FJME-4536.pdf | R6 Rivera Cortez & Sotres-Ramos |
| guan2012.pdf | R27 Guan |
| hauck1986.pdf | Old B Hauck & Anderson |
| Improved-confidence-estimation-for-the-binomial-proportion-with-applications-to-clinical.pdf | R4 Yang et al. |
| Locally correct confidence intervals for discrete sampling distributions.pdf | R24 Garthwaite et al. (image-only duplicate of the next file) |
| mathematics-12-00190-v2-1.pdf, mathematics-12-00190-v2.pdf | R51 Roldan-Nofuentes et al. (byte-identical duplicates) |
| mathematics-13-00161-v2.pdf | R35 Hu et al. |
| mathematics-13-03988-v2.pdf | R8 Antwi et al. |
| mathematics-14-00045.pdf | R43 Wu & Vos |
| miettinen1985.pdf | Old A4 Miettinen & Nurminen |
| newcombe1998.pdf | Old A3 Newcombe (single proportion) |
| Optimal-confidence-interval-for-the-difference-between-proportions.pdf | R40 Peer & Azriel |
| peizer1968.pdf | Old B Peizer & Pratt, Part I |
| pratt1968.pdf | Old A1 Pratt, Part II |
| PropTestR.pdf | R56 PropTestR manual |
| reiczigel2003.pdf | R28 Reiczigel |
| s00362-026-01892-1.pdf | R1 Konietschke & Brunner |
| sampson2020.pdf | Extra: Sampson & Gail |
| santner1980.pdf | Old B Santner & Snell |
| schilling2014.pdf | R26 Schilling & Doi |
| Stat - 2024 - Andersson - A Note on Confidence Intervals for a Binomial p Andersson Nerman vs Wilson.pdf | R22 Andersson (2024) |
| Statistica Neerlandica - 2026 - Garthwaite - Locally correct confidence intervals for discrete sampling distributions.pdf | R24 Garthwaite et al. (full text) |
| sterne1954.pdf | Old B Sterne |
| vollset1993.pdf | Old B Vollset |
| wilson1927.pdf | Old B Wilson |
| zenodo_binomialproportion.pdf | R17 Willink |
| ІТКІ_23_2_2026_164700_03-08-2026_10-17-55-66.pdf | R37 Markov |
