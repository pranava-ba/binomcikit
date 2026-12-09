# Glossary

Every technical term used anywhere in these docs is defined here in plain language,
with a tiny example. Terms are hyperlinked throughout the site — click any linked
word to jump here. New terms are added as each method is documented.

:::{glossary}
proportion
  The fraction of {term}`trial`s that turn out to be "successes". Flip a coin 10
  times, get 6 heads → the observed proportion of heads is 6/10 = 0.6. We usually
  want the *true*, unknown proportion, which we call {term}`theta`.

trial
  One repetition of a yes/no experiment — a single coin flip, one patient either
  recovering or not, one manufactured part passing or failing.

Bernoulli trial
  A {term}`trial` with exactly two outcomes, conventionally "success" (1) and
  "failure" (0), where the chance of success is the same every time.

success
  The outcome we are counting. It need not be "good": for a defect rate, a
  "success" is a defective part. What matters is that we count it consistently.

binomial
  The pattern from adding up *n* independent {term}`Bernoulli trial`s: the number
  of successes *x* out of *n*. Written *X* ~ Binomial(*n*, {term}`theta`).

theta
  (θ) The true, unknown {term}`probability` of {term}`success` on one {term}`trial`
  — the number we are trying to estimate. Always between 0 and 1.

probability
  A number between 0 and 1 saying how likely something is: 0 = impossible,
  1 = certain, 0.5 = a fair coin's chance of heads.

random variable
  A quantity whose value depends on chance — e.g. *X*, the number of successes you
  will observe. Uncertain before the experiment, a fixed number after.

estimate
  A single best-guess value for an unknown quantity, computed from data — e.g. the
  observed proportion p̂ = x/n estimates {term}`theta`.

confidence interval
  A *range* of plausible values for {term}`theta`, instead of a single
  {term}`estimate`. A "95% confidence interval" comes from a recipe that, used
  over and over on fresh data, traps the true {term}`theta` about 95% of the time.

confidence level
  The advertised success rate of a {term}`confidence interval` recipe, e.g. 95%.
  Equal to 1 − {term}`alpha`.

alpha
  (α) The allowed error rate of a {term}`confidence interval`: α = 0.05 pairs with
  a 95% {term}`confidence level`. Smaller α → wider, safer intervals.

coverage
  How often a {term}`confidence interval` recipe *actually* traps the true
  {term}`theta`. Ideally this matches the {term}`confidence level`; measuring when
  it does not is a core purpose of this package.

expected length
  The average width (upper minus lower) of a {term}`confidence interval`. Narrower
  is more informative — but not if it costs {term}`coverage`.

quantile
  The value below which a given fraction of a distribution lies. The 0.975 quantile
  of the standard normal (≈ 1.96) is the multiplier behind most 95% intervals.

prior
  In {term}`Bayesian` methods, what you believed about {term}`theta` *before* seeing
  data, written as a distribution (often a {term}`Beta distribution`).

posterior
  Your updated belief about {term}`theta` *after* combining the {term}`prior` with
  the data, via Bayes' rule.

Bayesian
  An approach that treats the unknown {term}`theta` as itself uncertain, described by
  a {term}`prior` that data updates into a {term}`posterior`. The alternative,
  "frequentist", treats {term}`theta` as a fixed unknown constant.

Beta distribution
  A flexible distribution on values between 0 and 1, written Beta(a, b). It is the
  natural {term}`prior` for a {term}`proportion` because the {term}`posterior` is
  again a Beta — which keeps the maths clean.

conjugate prior
  A {term}`prior` chosen so the {term}`posterior` stays in the same family, turning Bayes' rule into
  simple arithmetic. For the {term}`binomial` the {term}`Beta distribution` is conjugate: a Beta(a, b)
  prior with x successes in n trials gives a Beta(a + x, b + n − x) posterior — just add the successes
  to a and the failures to b.

credible interval
  The {term}`Bayesian` counterpart of a {term}`confidence interval`: a range that holds a stated
  share (say 95%) of the {term}`posterior` probability for {term}`theta`. You read it directly —
  "there is a 95% chance θ is in here, given my data and {term}`prior`" — which is *not* what a
  frequentist confidence interval says.

posterior mean
  The average of the {term}`posterior` distribution — the Bayesian point {term}`estimate` of
  {term}`theta`. For a Beta(x+a, n−x+b) posterior it is (x+a)/(n+a+b), which, unlike p̂ = x/n, is
  pulled slightly toward the {term}`prior` (so it is nonzero even at x = 0).

highest posterior density interval
  (HPD) The **shortest** {term}`credible interval` with the required probability — every point
  inside it is more probable than every point outside. It differs from the equal-tailed (quantile)
  credible interval when the {term}`posterior` is skewed, and near a boundary it can be one-sided.

Bayes factor
  A number weighing how well two hypotheses about {term}`theta` explain the data: the ratio of the
  data's probability under one to its probability under the other. Unlike a p-value it can support
  *either* hypothesis, and is read on an interpretive (Jeffreys) scale from "bare mention" to "strong".

empirical Bayes
  A shortcut that **estimates the {term}`prior` from the data itself** (here by fitting the
  Beta-Binomial marginal likelihood) instead of choosing it up front, then proceeds as usual to a
  {term}`posterior` and a {term}`credible interval`.

posterior probability
  The probability of a statement about {term}`theta` read straight off the {term}`posterior` — for
  example P(θ < 0.05 | data), the posterior area below a threshold. A question a frequentist
  {term}`confidence interval` cannot answer directly.

posterior predictive
  The probability of a **future** result — e.g. how many successes in the next m trials — obtained by
  averaging the ordinary prediction over the whole {term}`posterior` for {term}`theta`, so it honestly
  includes your remaining uncertainty about θ.

continuity correction
  A small ± adjustment applied when approximating discrete {term}`binomial` counts by
  a smooth (normal) curve, to improve accuracy for small *n*.

normal distribution
  The symmetric "bell curve", the most common shape for random variation. Many methods approximate
  the wobble of a {term}`proportion` with a normal curve; the approximation is good in the middle and
  poor near 0 and 1.

central limit theorem
  (CLT) The reason the normal curve appears everywhere: the average (or sum) of many small independent
  pieces is approximately {term}`normal distribution`-shaped, whatever the pieces look like. A
  {term}`proportion` is an average of 0/1 {term}`Bernoulli trial`s, so for large *n* it is roughly
  normal — the basis of the Wald interval.

delta method
  A rule for the {term}`standard error` of a *transformed* {term}`estimate`: if you apply a smooth
  function g, then Var(g(p̂)) ≈ g′(θ)²·Var(p̂). It explains why moving to the {term}`log-odds` or arcsine
  scale changes (and can stabilise) the wobble.

standard error
  How much an {term}`estimate` typically wobbles from sample to sample. For a
  {term}`proportion` p̂ from *n* trials it is √(p̂(1−p̂)/n) — smaller for larger *n*.

sampling variability
  The fact that a statistic like p̂ changes from one sample to the next purely by chance, even though
  the true {term}`theta` is fixed. Its typical size is the {term}`standard error`, which shrinks like
  1/√n — quadruple the data to halve the wobble. It is the reason a single {term}`estimate` needs a
  {term}`confidence interval` around it.

variance-stabilising transformation
  A change of scale chosen so an {term}`estimate`'s wobble ({term}`standard error`) is
  roughly the *same size wherever the truth sits*. For a {term}`proportion` the arcsine
  transform φ = arcsin√p̂ does this: its wobble is about 1/(2√n) for *every* {term}`theta`.
  That lets you build a simple symmetric interval on the φ-scale, then map it back.

back-transformation
  Undoing a {term}`variance-stabilising transformation` to return an interval to the
  original 0–1 {term}`proportion` scale. The arcsine interval is built in φ and mapped
  back with p = sin²(φ). (Mapping only the *endpoints* is what makes arcsine misbehave at
  the boundary — see the {doc}`arcsine <methods/arcsine>` page.)

odds
  The number of successes per failure: odds = p / (1 − p). A {term}`proportion` of p = 0.8
  is odds of 4 (four successes for every failure, "4 to 1"). Odds run from 0 to ∞.

log-odds
  (the **logit**) The natural log of the {term}`odds`: logit(p) = ln(p / (1 − p)). It
  stretches the 0–1 {term}`proportion` scale out to the whole line (−∞ to +∞), so a
  symmetric interval built there can never fall outside 0–1 once mapped back. logit(0.5) = 0.

expit
  (the **logistic function**) The inverse of {term}`log-odds`: expit(u) = 1 / (1 + e^−u).
  It squashes any number on the line back into (0, 1). Used to {term}`back-transformation`
  a logit-scale interval to a {term}`proportion`. expit(0) = 0.5.

tail probability
  The chance, if {term}`theta` were some value, of seeing a result **as or more extreme** than
  the one observed. Adding up binomial probabilities in the tail is how an **exact** interval
  decides which θ are still plausible. Example: with n = 10, θ = 0.5, the chance of ≥ 9 heads is a
  small upper-tail probability.

Clopper–Pearson
  The **exact** {term}`confidence interval`, built by inverting the exact binomial test using
  {term}`tail probability`s rather than a normal approximation. Its {term}`coverage` is guaranteed
  to be at least the nominal level (never below), at the cost of being noticeably wide. It is the
  `e = 1` end of binomcikit's tunable exact family (see the {doc}`exact <methods/exact>` page); the
  logit method borrows its one-sided form at x = 0 and x = n.

Mid-P
  A less-conservative **exact** interval that counts only **half** of the observed outcome's
  probability in the {term}`tail probability`, instead of all of it. This trims {term}`Clopper–Pearson`'s
  excess width and pulls {term}`coverage` closer to nominal (occasionally a hair below). It is the
  `e = 0.5` setting of the exact family.

acceptability function
  In Blaker's method, γ(x, θ): the probability, if θ were true, of seeing an outcome whose *smaller*
  {term}`tail probability` is no larger than the one you observed. The Blaker interval keeps every θ
  with γ(x, θ) ≥ {term}`alpha`. See the {doc}`Blaker <methods/blaker>` page.

nested interval
  An interval that is always **contained inside** another. Blaker's interval is nested inside
  {term}`Clopper–Pearson` — never wider — which is how it keeps the exact coverage guarantee while
  wasting less width.

t-distribution
  (Student's *t*) A bell curve like the normal but with **heavier tails**, used as the
  reference curve when the {term}`standard error` is itself *estimated* from the data rather
  than known. It is controlled by its {term}`degrees of freedom`: few → fat tails (wider
  intervals); many → it becomes the normal curve. Its 0.975 {term}`quantile` is > 1.96.

degrees of freedom
  A number that sets the shape of a {term}`t-distribution` — roughly, how much information the
  data carry about the spread. More trials → more degrees of freedom → tails closer to normal.

Satterthwaite approximation
  A standard recipe for the *effective* {term}`degrees of freedom` to use when a variance is
  estimated: it matches the estimator's mean and variance to a scaled chi-squared. The
  **Wald-T** method uses it to pick the {term}`t-distribution` that best fits each (x, n).

critical value
  The {term}`quantile` of a reference curve (usually the normal) that sets how many
  {term}`standard error`s wide an interval reaches. For 95% it is ≈ 1.96.

hypothesis test
  A yes/no procedure that asks whether the data look surprising under a {term}`null hypothesis`
  value of {term}`theta`. If they are surprising enough (past a {term}`critical value`) the value is
  *rejected*; otherwise it is *kept*. A test has a fixed *size* {term}`alpha` — its chance of
  wrongly rejecting a true value — and that size is what a {term}`test inversion` turns into coverage.

null hypothesis
  A specific value we provisionally assume for {term}`theta` — say θ = 0.3 — so we can
  ask whether the observed data look surprising *if that value were true*. Written H₀.

p-value
  The probability, *if the {term}`null hypothesis` were true*, of seeing data at least as extreme as
  what you observed. A small p-value means the data are surprising under H₀. It is the mirror image of a
  {term}`confidence interval`: a two-sided test rejects θ₀ at level {term}`alpha` exactly when θ₀ falls
  outside the 1 − α interval. Example: for x = 3 in n = 20, testing θ₀ = 0.1 gives
  `scipy.stats.binomtest(3, 20, 0.1).pvalue ≈ 0.44` — not surprising, and indeed 0.1 sits inside the
  interval.

score test
  A hypothesis test for a {term}`null hypothesis` value of {term}`theta` that measures
  the {term}`standard error` *at the value being tested* (under H₀), not at the observed
  {term}`estimate` p̂. This one change is what makes the **Wilson** interval better
  behaved than **Wald**, whose {term}`standard error` uses p̂.

test inversion
  Building a {term}`confidence interval` as the set of all {term}`null hypothesis`
  values a test would *not* reject at level {term}`alpha`. Inverting the {term}`score
  test` gives the Wilson interval; inverting the exact binomial test gives Clopper–Pearson.

tuned interval
  A classical {term}`confidence interval` whose width parameter (the normal quantile, or for Clopper–Pearson the
  tail probability) is *chosen* so that the exact {term}`coverage` curve satisfies a criterion, instead of being
  fixed at 1.96. `tune="acd"` makes the average coverage exactly 1 − {term}`alpha`; `tune="l2"` minimises the
  squared deviation of the curve from 1 − alpha. See {doc}`methods/extended_approx`.

relative margin of error
  The margin of error divided by the proportion, ε_R = ε / p. A fixed margin such as 0.05 is
  fine at p = 0.1 but meaningless at p = 0.001; for rare events the precision target should be a
  fraction of p (McGrath & Burke recommend 0.1 to 0.5). See {doc}`planning`.

worst-case width
  The largest {term}`confidence interval` width over every possible count x. Planning to this, rather than
  to the width at a guessed p, gives a sample size that holds whatever the data turn out to be.

prior expected width
  The width of an interval averaged over the *prior predictive* distribution of the count x: the width you should
  expect if the true proportion really is drawn from your Beta prior (Yang, Kang & Puza 2023). A criterion for how
  much precision an interval delivers where the prior says p is likely to be.

interval score
  A proper scoring rule for an interval [l, u] and the true value θ: the width plus (2/{term}`alpha`) times the
  distance by which θ lies outside it. Lower is better. It charges for the amount of non-coverage, not just its
  frequency (Gneiting & Raftery 2007; Hofer & Held 2022).

admissible interval
  A confidence interval that cannot be made shorter (contained in itself at every x) without losing its coverage
  guarantee. Among exact intervals there are many admissible ones; Wang's construction squeezes
  Clopper–Pearson one outcome at a time to obtain a unique one. See {doc}`methods/extended_exact`.

acceptance interval
  For a true proportion p, the run of outcomes {l, …, u} a confidence procedure treats as consistent with p.
  A procedure is a rule choosing one acceptance interval for each p; x is in the confidence set for p exactly when
  l ≤ x ≤ u. The length/coverage optimal (LCO) interval picks the shortest ones, and among those the highest coverage.

capture–recapture
  Estimating a population size N by marking M individuals, releasing them, and counting how many of a later sample of n
  are marked (x). The count x is hypergeometric; its exact interval for N (admissible or Konijn-type) has an unbounded upper limit when x = 0.

Berger–Boos restriction
  A way to reduce the conservatism of an exact unconditional test: maximise the p-value over a (1 − γ) confidence set
  for the nuisance parameter instead of over its whole range, and pay for it by lowering the test's size by γ (Berger & Boos 1994).
  In `diff_interval` it is the `berger_boos=γ` option of the exact methods.

paired proportions
  Two success proportions measured on the *same* subjects (before and after a treatment; two tests or two models on the same items). The data
  are a 2 × 2 table of agreement, and only the discordant pairs n12 and n21 bear on the difference; the tests and intervals for independent
  samples do not apply. See {doc}`methods/paired`.

McNemar test
  The test of equality of two paired proportions based on the discordant pairs: (n12 − n21)² / (n12 + n21) is approximately chi-square on
  one degree of freedom. Its exact counterpart is the binomial test of n12 given n12 + n21 with p = 1/2.

non-inferiority
  Showing that a new treatment is not worse than a control by more than a pre-specified margin: a one-sided test of H0: p1 − p2 ≤ −Δ
  (Farrington & Manning 1990 use the score statistic with the variance at the restricted maximum-likelihood estimates). Equivalence is two such
  one-sided tests (TOST). See {doc}`methods/ratio_noninferiority`.

discreteness
  The fact that a {term}`binomial` count $x$ can only take the whole-number values 0, 1, …, n.
  Because the interval jumps only at those finitely many counts, {term}`coverage` as a function of
  {term}`theta` is a jagged step function rather than a flat line — no method can hold *exactly*
  95% at every θ. It is the root reason coverage oscillates.

likelihood
  How probable the observed data are, read as a function of the unknown {term}`theta`. For x
  successes in n trials it is ∝ θ^x (1−θ)^(n−x). The θ that maximises it is the
  {term}`maximum likelihood estimate`.

maximum likelihood estimate
  (MLE) The parameter value that makes the observed data most probable. For a
  {term}`binomial`, the MLE of {term}`theta` is just the observed {term}`proportion` p̂ = x/n.

likelihood-ratio statistic
  A measure of how much *worse* a candidate {term}`theta` fits than the best fit (the
  {term}`maximum likelihood estimate`): 2·[ln {term}`likelihood`(p̂) − ln likelihood(θ)]. It is 0
  at p̂ and grows as θ moves away. Keeping the θ with a small enough statistic gives a
  {term}`confidence interval`.

Wilks' theorem
  The result that, for large n, the {term}`likelihood-ratio statistic` follows a chi-squared
  distribution with one degree of freedom. That is why the interval's cutoff is z² (≈ 1.96² for
  95%): z² is the matching chi-squared {term}`quantile`.

Agresti–Coull
  A simple repair of the **Wald** interval: add about two successes and two failures to the data
  before applying the Wald formula. It fixes most of Wald's {term}`coverage` problem.

zero-width interval
  (ZWI) A {term}`confidence interval` that has collapsed to a single point — it claims a certainty
  it does not have. Wald produces one at x = 0 and x = n.

aberration
  A confidence limit that behaves badly — e.g. running past a sensible boundary, or moving in the
  wrong direction. binomcikit reports these as the LABB / UABB flags.

bootstrap
  A way to build a {term}`confidence interval` by *simulating* many alternative datasets from the
  one you observed, instead of using a formula. Compute the statistic (here, the proportion) on
  each simulated dataset, then read the interval off the spread of results.

resampling
  Drawing a new, same-size dataset from an existing one (with replacement, in the ordinary
  bootstrap) to see how much a statistic would vary if you had collected the data again.

percentile interval
  The simplest {term}`bootstrap` {term}`confidence interval`: run B {term}`resampling` replicates,
  sort the resulting statistic values, and take the α/2 and 1 − α/2 {term}`quantile`s of that
  sorted list as the interval's ends.

BCa
  Bias-Corrected and accelerated — a refinement of the {term}`percentile interval` that adjusts for
  skew and bias in the bootstrap distribution before reading off the endpoints. Usually more
  accurate than the plain percentile method, but undefined when every resample is identical (e.g.
  x = 0 or x = n), since it divides by a measure of spread that is zero there.

median-unbiased estimator
  (MUE) A point estimate of {term}`theta` chosen so that θ is equally likely to be observed above
  or below the true value — unlike the {term}`maximum likelihood estimate` p̂ = x/n, it is never
  exactly 0 or 1, which matters for methods (like the smooth {term}`bootstrap`) that divide by or
  transform the estimate.

smooth quantile function
  A continuous stand-in for a discrete dataset's {term}`quantile` function, used so that
  {term}`resampling` produces a smooth spread of values instead of only the handful of values
  (k/n) the raw 0/1 data can take. The device Wang & Hutson (2013) use to fix the ordinary
  bootstrap's worst failure mode near θ ≈ 0, 1.

B-spline
  A curve built by smoothly stitching together short polynomial pieces ("basis splines") at a set
  of join points called knots. binomcikit uses one fixed cubic B-spline — its shape is entirely
  determined by numbers printed in a paper, not fit to any data at runtime — to convert a simulated
  {term}`bootstrap` mean back into a proportion.

CI-test duality
  The fact that a two-sided level-α {term}`hypothesis test` and a (1 − α) {term}`confidence interval`
  say the same thing: a value θ₀ is rejected by the test exactly when it falls outside the interval.
  binomcikit's `pvalue`/`reject` are defined directly from this — the smallest α at which θ₀ falls
  outside a method's own CI — so they work for any method, not just ones with a separate test formula.

sample size
  How many {term}`trial`s a study needs, decided *before* collecting data — usually by picking the
  smallest n whose {term}`confidence interval` is no wider than some target, planning around a
  guessed {term}`proportion`.

statistical power
  The probability a study correctly detects a real effect — rejects a false {term}`null hypothesis`
  — if run with a given sample size. Higher power needs more {term}`trial`s, or a bigger true
  difference from the value being tested.

effect size
  How far the *true* proportion actually is from the value a {term}`hypothesis test` is checking
  against (θ₀). A bigger effect size is easier to detect — it takes fewer {term}`trial`s to reach
  good {term}`statistical power`.

conservative
  An interval whose {term}`coverage` is *above* the nominal {term}`confidence level` — it is wider
  than it needs to be. A 95% interval that really covers 98% of the time is conservative: safe, but
  you pay for the safety in length. {term}`Clopper–Pearson` is the classic example.

exact interval
  An interval whose {term}`coverage` is guaranteed to be *at least* 1 − {term}`alpha` for **every**
  true {term}`theta` — not just on average — because it is built from the binomial distribution itself
  rather than a normal approximation. Every exact interval is {term}`conservative` somewhere, because
  the binomial is {term}`discreteness`-limited.

nuisance parameter
  A quantity the problem needs but you do not care about. For the {term}`risk difference` p₁ − p₂ you must also
  know *where* the two rates sit (p₂ = 0.1 or p₂ = 0.5): the difference alone does not fix the data's distribution.
  Exact two-sample methods deal with it by taking the **worst case** over it.

exact unconditional interval
  An {term}`exact interval` for a difference of two proportions that treats both group sizes as fixed and the
  {term}`nuisance parameter` as unknown: a value of p₁ − p₂ is kept unless an exact test rejects it *however* the
  other rate turns out, so coverage is at least 1 − {term}`alpha` for every (p₁, p₂). It enumerates every
  possible table, so it suits small and moderate samples. Chan–Zhang, Agresti–Min and Santner–Snell are examples.

tail method
  Building a two-sided interval from two one-sided tests of size α/2, one for each end (Clopper–Pearson does this
  for one proportion). The alternative is to invert a single two-sided test of size α, which is usually shorter.

randomised interval
  An interval that uses an extra random number (a coin flip you control) to get *exactly* 1 − α
  coverage at every θ — the one thing no non-random interval can do. The price: two analysts can get
  different intervals from the same data. Witting's/Stevens' interval is the classic example; a
  fixed `seed` makes yours reproducible.

coverage cycle
  The stretch of true θ between two consecutive interval endpoints. {term}`Coverage` jumps (a
  "spike") each time θ crosses an endpoint and then drifts smoothly until the next one; the saw-tooth
  between spikes is one cycle. The {term}`locally correct` criterion looks at the *average* over each cycle.

locally correct
  (Garthwaite, Moustafa & Elfadaly 2024.) An interval estimator is locally correct if, for each tail,
  the {term}`coverage` averaged over every {term}`coverage cycle` is at least 1 − α/2. It is weaker
  than "covers at least 1 − α everywhere" (so it can be shorter) but stricter than "roughly 95% on
  average" (it has a precise pass/fail definition). Clopper–Pearson passes; Wilson does not.

concentration inequality
  A mathematical guarantee that a sample proportion rarely strays far from the truth, valid at *every*
  sample size (no {term}`central limit theorem` needed): Hoeffding, Chernoff (KL) and Bernstein bounds.
  Inverting one gives an interval with guaranteed {term}`coverage` — always {term}`conservative`, but
  honest at tiny `n`.

Kullback–Leibler divergence
  (KL.) A measure of how different one coin is from another: KL(p ‖ q) is large when a coin with heads
  rate q would rarely produce a sample that looks like heads rate p. Chernoff's bound says the chance of
  seeing p̂ when the truth is q is at most exp(−n·KL(p̂ ‖ q)); inverting it gives the Chernoff–KL interval.

power divergence
  (Cressie–Read.) A one-parameter family of "distance between observed and expected counts"
  statistics, indexed by λ. λ = 1 is Pearson's (the Wilson/score interval), λ = 0 is the
  {term}`likelihood-ratio statistic`, λ = −½ is Freeman–Tukey, and λ = 2/3 is Cressie & Read's own
  recommendation. Inverting the statistic gives one interval per λ.

higher-order likelihood
  Refinements of the {term}`likelihood-ratio statistic` whose normal approximation is accurate to
  *third* order instead of first. Barndorff-Nielsen's r\* adds one correction term to the signed
  likelihood-ratio root, giving intervals with almost exact {term}`coverage` and no discreteness repair.

confidence sequence
  A sequence of intervals, one per sample size t = 1, 2, 3, …, such that **all of them** contain the
  truth simultaneously with probability at least 1 − α. Because they are {term}`anytime-valid`, you
  may look after every observation and stop whenever you like.

anytime-valid
  Valid no matter *when* you look or stop. A fixed-n 95% interval is only 95% if you decided n in
  advance; peek after every trial and stop when it looks good and its real error rate balloons. An
  anytime-valid interval (a {term}`confidence sequence`) keeps its 1 − α guarantee under peeking and
  optional stopping.

martingale
  A fair-game process: your expected wealth after the next bet equals your wealth now. A *test
  martingale* is a nonnegative one that starts at 1 and is a fair game if a hypothesised
  θ is true. {term}`Ville's inequality` says it rarely ever grows large.

Ville's inequality
  For a nonnegative {term}`martingale` starting at 1, the chance it **ever** reaches 1/α is at most α.
  It is the whole reason betting works: if a hypothesised θ lets a gambler get rich, reject that θ; the
  θ's the gambler cannot beat form a {term}`confidence sequence`.

betting interval
  (Waudby-Smith & Ramdas 2024.) A confidence interval from a game: for each candidate θ a gambler
  bets on the data, and the interval is every θ that cannot be bankrupted. Variance-adaptive — much
  shorter than Hoeffding when θ is near 0 or 1 — and the numerically tightest known interval for
  bounded data. *Hedged* betting runs a bet "θ is above m" and one "below m" at once.

mixture martingale
  Average a family of {term}`martingale`s over a prior on the alternative. For a coin the average is
  a closed-form ratio of {term}`Beta distribution` functions, so the resulting
  {term}`confidence sequence` is exact in (x, n) — no simulation. Wider than a fixed-n interval; that is the price of
  being {term}`anytime-valid`.

derandomisation
  Removing the dependence on an arbitrary random choice. A betting interval depends on the *order* of
  the successes and failures; averaging its capital over many random orderings gives an interval that
  depends on (x, n) only, and is still valid (by Markov's inequality).

plug-in width
  In sample-size planning: the interval width you would get *if* the sample proportion came out
  exactly as you guessed. PASS plugs in a real-valued proportion (x = p·n need not be an integer);
  rounding x to a whole number is a different, slightly noisier plan.

assurance
  The probability that your *realised* interval turns out narrower than your target. Planning at
  a plug-in proportion ignores the scatter of real data; assurance (SAS's `PROBWIDTH`) is the
  chance you actually get the width you wanted.

equivalence test
  A test that tries to *prove* θ is close to a target, rather than different from it. The standard
  procedure (TOST — two one-sided tests) rejects only if both "θ is above the lower margin" and
  "θ is below the upper margin" are rejected.

success-run test
  A zero-failure plan: test n items and accept only if none fail. The smallest n that proves the
  defect rate is below p with confidence C is ln(1 − C) / ln(1 − p) — about 3/p at 95%
  (the "rule of three").

average length criterion
  (ALC.) A Bayesian sample-size rule: the smallest n whose *expected* credible-interval length —
  averaged over the data you might see — is at most a target. The *worst outcome criterion* (WOC)
  asks that it hold for **every** possible outcome.

analytic bootstrap
  For a proportion the {term}`bootstrap` distribution of the number of successes is *exactly*
  Binomial(n, x/n) — so the percentile interval is just a binomial quantile, with no resampling, no
  random seed and no Monte-Carlo error.

risk difference
  The difference between two groups' success rates, p₁ − p₂ (for example treatment minus control).
  A confidence interval for it says how much better one group did, and whether "no difference"
  (0) is plausible. See {doc}`methods/two_proportions`.

score interval
  The set of hypothesised values a {term}`score test` does not reject. For one proportion it is
  the Wilson interval; for the {term}`risk difference` it is the Mee or Miettinen–Nurminen
  interval, which has no closed form and is found by root-finding.

restricted maximum likelihood estimate
  The most likely values of the parameters *given that a constraint holds* — for the
  {term}`risk difference`, the pair of success rates (p̃₁, p̃₂) that best fit the data while
  satisfying p₁ − p₂ = δ. The score interval measures how far the data are from δ using the
  variance computed at this estimate rather than at the raw proportions.
:::

---

*This page holds the shared vocabulary; individual method pages add their own terms
and link back here. See the docs convention in {doc}`foundations/index`.*
