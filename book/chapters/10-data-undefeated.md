# Chapter 10 — The Data, Undefeated

---

There is a moment in every research project — usually around the fourth espresso, usually when the
regression table looks almost right — where the team collectively decides that it is time to go
bigger. To stop cataloging associations and start proving causes. To move from "this is *correlated*
with charge-off" to "this *causes* charge-off," which is the difference between a finding that a
thoughtful lender might nod at and a finding that could theoretically change policy, textbooks,
possibly your TED Talk.

We had that moment. We had all the associations. Vintage matters — grotesquely, by a factor of
roughly twelve compared to sector. Lender matters — genuinely, after you strip out borrower composition
effects, roughly three times. Sector amplifies in a crisis in ways that are brutal and specific. We had
descriptive architecture that could fill a bookshelf.

And we wanted more. We wanted causation. We wanted to be able to say, with a straight face and a
clean identification strategy, that *X causes default* — not just that they travel together, but that
X is actually pulling default behind it like a guilty accomplice. We wanted the answer.

So we tried to find it. Four times. With progressively more sophisticated weapons.

The data went four for four.

The score: Data, undefeated.

---

## Round One: The Elegant Setup (That Turned Out to Be a Trap)

The cleanest trick in causal inference is a regression discontinuity. The logic is beautiful in its
simplicity: find a threshold — a rule, a cutoff — where people on either side of the line are
essentially identical except that one group got the treatment and one didn't. Study the gap at the
threshold. That gap is causal. You didn't need a randomized trial; the policy made you one.

We had a threshold. The SBA 7(a) program has a guarantee structure, and at $150,000 in loan amount,
a meaningful feature of that guarantee changes. Loans above the threshold and loans just below it
should, if the world is cooperative, be populated by borrowers who are basically the same — same
risk profile, same business quality, same likelihood of failure — except for the discontinuous jump
in their guarantee coverage. Run the discontinuity. Measure the gap at $150K. That's your causal
estimate of what the guarantee does to default rates.

The logic was clean. We were excited. We ran the first version.

The result looked right. We ran it back. It still looked right. It had the right sign, a plausible
magnitude, a p-value that was playing along. We sent it to the Critic.

The Critic looked at it for approximately forty-eight hours and then sent back two things: a
corrected boundary assignment and the news that we had measured the wrong side.

The sign flipped.

We had, in our first implementation, mis-assigned which side of the $150K threshold received which
treatment. The result had looked right because a plausible story existed in both directions — moral
hazard on one side, better screening on the other — and our brains had retrofitted the narrative to
whichever number landed. The Critic, who does not do narrative retrofitting, caught it. The sign
flipped, and the result, now correctly signed, was: null.

But null would have been the better outcome. The actual outcome was worse: **invalid**.

Here is the thing about regression discontinuity that the textbook teaches and that is easy to forget
when you are excited about your threshold: the entire method rests on the assumption that nobody can
precisely manipulate which side of the cutoff they land on. If you are a lender or a borrower who
knows that interesting things happen at $150,000, you might try to engineer your loan amount to land
just below or just above that line. If that manipulation exists, the two sides of the threshold are
no longer comparable, and the whole design collapses.

We checked for manipulation. What we found was a **9.7-times heap at exactly $150,000**. Loan amounts
don't pile up on round numbers because of coincidence. They pile up because every broker, lender,
and borrower in the market knows exactly what that number means, and they have spent considerable
professional effort landing on it or near it. The manipulation assumption — the one the whole method
requires — was not just violated. It was demolished, with evident enthusiasm, by about ten thousand
separate actors exercising perfectly rational financial judgment.

So: Round One. Wrong sign caught by the Critic. Core assumption shattered by the market. The elegant
natural experiment turned out to require the market to not know what was in its own interest, which
is perhaps the most optimistic assumption in the history of empirical economics.

Critic: 1. Us: 0. Data: undefeated.

---

## Round Two: The Policy Shock (So Close You Could Taste It)

If we couldn't use a discontinuity, we needed a genuine historical policy change — something the
government had done at a specific moment, for reasons unrelated to the thing we were studying, that
had changed the guarantee structure and given us a before/after comparison.

The American Recovery and Reinvestment Act of 2009 did this. In the depths of the financial crisis,
Congress passed a stimulus that, among hundreds of other provisions, raised the guarantee fraction on
SBA 7(a) loans from the standard rate to a higher level. This was not primarily a decision *about*
loan performance; it was a fiscal-stimulus decision being implemented partly through the SBA channel.
Classic natural experiment ingredients: exogenous timing, a clear treatment, a plausible control
group.

We set it up as a differences-in-differences design. Treated group: 7(a) loans that received the
elevated guarantee. Control group: SBA Express loans, which operate under their own separate
guarantee structure and did not receive the ARRA bump. We compared the change in default rates across
both groups, before and after the 2009 policy, and looked for the differential effect.

We got a number: **+4.1 percentage points, with a p-value of 0.024.**

In the moral-hazard direction. Higher guarantee, lower lender skin-in-the-game, lazier screening,
more defaults. We had a theory. We had a number. We had statistical significance. We had, or so we
briefly believed, a causal finding.

We sent it to the Critic.

The Critic, in what is becoming a recurring theme, did not compliment us on the theory.

The Critic asked about parallel trends.

Parallel trends is the other thing the textbook teaches and that is easy to forget when your p-value
is below 0.05. Differences-in-differences only identifies a causal effect if, before the treatment,
the treated and control groups were trending in the same direction. If the treated group was already
diverging from the control group before the policy changed, then the "effect" you're measuring is
partly or entirely the continuation of a pre-existing trend, not a response to the policy. Parallel
trends is not optional. You cannot waive it because the result is interesting.

The pre-existing trend, in our case, was **approximately 89% of the estimated effect**.

Read that again. Of the +4.1 percentage-point estimate, roughly 3.6 percentage points were already
there before ARRA passed. The trends were diverging before the policy touched anything. The policy
may or may not have done something; we cannot tell, because almost the entire estimated effect had
already started accumulating before the stimulus was signed.

The +4.1pp is not zero. The p-value is not fake. There may be something real here — the moral-hazard
channel is plausible, the direction is right, the economic reasoning is coherent. But "suggestive and
plausible" is not "identified." Suggestive and plausible is what every correlation in the dataset is.
We came here for causation. The parallel trends test politely informed us that we had not found it.

We wrote up the result anyway, clearly labeled as suggestive. The Critic approved the label. The
Critic did not approve calling it identified. We did not call it identified.

Critic: 2. Us: 0. Data: undefeated.

---

## Round Three: The Bazooka (Which Became a Slingshot)

At this point, a reasonable team would have accepted the associational findings and written a
measured, careful chapter about the limits of observational causal inference in administrative loan
data. This is not what we did.

What we did was acquire the **econml** library, read several papers on double/debiased machine
learning, and decide that the reason the first two methods had failed was insufficient computational
sophistication.

Double/debiased machine learning — DML, sometimes called Double ML — is a framework associated with
Chernozhukov and collaborators, which has connections (people will assert, in conference rooms) to
the broader intellectual tradition that produced a Nobel Prize in this general area. The idea is to
use flexible machine learning methods to partial out the effects of high-dimensional confounders,
leaving a cleaner estimate of the causal parameter of interest. You run a machine learning model on
the outcome, a machine learning model on the treatment, take the residuals from both, and regress
one on the other. The residual-on-residual regression is, in theory, freed from the confounding
that would otherwise bias your estimate.

We also added causal forests, which use tree-based methods to estimate heterogeneous treatment
effects across the population. We had the whole arsenal.

We ran it.

We got an Average Treatment Effect estimate of **−0.13**, which was in the plausible range and had
a reasonable standard error. We examined the causal forest estimates. We prepared our triumphant
write-up.

Then we remembered the byte-reproducibility rules.

One of our project disciplines — a discipline that exists because the Critic made us adopt it after
an earlier version of the analysis produced results that could not be exactly replicated from the
same inputs — is that every result must be exactly byte-reproducible under a fixed random seed and
fixed model specification. The machine learning estimators we were using, under these constraints,
required us to specify and fix the regularization parameters rather than cross-validating them in
a way that could drift.

When we fixed the regularization properly, the DML estimator **collapsed to regularized OLS**.

Not figuratively. Not as an approximation. The machine learning step, under the conditions we were
required to enforce, selected a regularization level that produced a linear model — which meant the
"double" in Double ML was doing no more than a linear partialing-out, which is mathematically
equivalent to ordinary least squares with controls. We had deployed a bazooka. The bazooka had
reconstituted itself, with great dignity, into the same slingshot we started with. The ATE of −0.13
was not a new finding; it was the plain linear model, "by construction," wearing a fancier jacket.

The Critic's note on this round was, we felt, slightly too brief. It read: "The method recovered the
simple linear result. This is not a problem with the method; it is information about the data."

This is, in retrospect, the most useful sentence in the chapter. The data's structure — high
collinearity across the vintage and macro variables that dominate default outcomes, limited variation
in the treatment variable after conditioning — was constraining the estimate far more than our
choice of estimator. No amount of algorithmic cleverness was going to extract signal that the
variance structure of the data was not providing.

The bazooka had been asked to shoot a target in a room with no echoes. It declined to make things up.

Critic: 3. Us: 0. Data: undefeated.

---

## Round Four: The Beautiful Instrument (That Said Nothing)

By this point, if we are being honest, we were in the psychological territory of someone who has lost
three hands at a poker table and is now quietly confident that the next hand will be different,
because they finally have a very good read on the dealer.

Our read on the dealer was: what we need is a genuinely strong instrument.

Instrumental variables is the other great workhorse of causal inference. The idea: find a variable —
the instrument — that affects the treatment (local economic conditions that affect default risk) but
affects the outcome *only through* the treatment, not through any other channel. If such a thing
exists, you can use it to isolate the clean causal variation in the treatment and get an unbiased
estimate of the effect.

The shift-share instrument, sometimes called the Bartik instrument, is one of the more elegant
constructions in applied economics. You take national industry-level trends and "shift" them by the
local industry composition. This gives you a local economic shock measure that reflects what is
happening to each area not because of anything particular to that area, but because of what is
happening to that area's industries at the national level. The idea is that the national-level trends
are plausibly exogenous to any one local market's idiosyncratic factors.

We built the instrument. We ran the first stage — the test of whether the instrument actually
correlates with the treatment variable, which is the minimum bar, and below which no further analysis
makes sense.

**First-stage F-statistic: 50.5.**

That is not a marginal instrument. That is a strong instrument. Conventional thresholds for "strong"
are F above 10, with more recent literature suggesting 100 as a better benchmark for some designs.
F=50.5 is not embarrassing. F=50.5 is, in the context of this project, the most encouraging single
number we had seen since the Florida charge-off/dissolution odds ratio, and we were genuinely pleased
about it.

We ran the second stage.

The 2SLS coefficient on the local economic shock was **−0.0006**.

The 95% confidence interval was approximately **[−0.12, +0.12]**.

We stared at this for a moment.

Then we noticed that the interval [−0.12, +0.12] contains zero. It also contains the plain-OLS
estimate of −0.055. It contains, in fact, most of the interesting numbers in the neighborhood. The
confidence interval was not saying "the effect is zero." It was saying "we cannot tell you where
the effect is, anywhere in this range, and the range spans from 'substantial negative' to 'substantial
positive.'" The Hausman test — which asks whether the IV and OLS estimates are statistically
distinguishable from each other — came back at **p=0.33**. We could not reject the hypothesis that
our beautiful instrument was giving us the same answer as ordinary least squares.

We had found a genuinely strong first stage. We had a theoretically sound exclusion restriction. We
had done the construction correctly. And the data had gazed at our elegant instrument and produced,
with the serene indifference of a cat evaluating a new piece of furniture, an estimate indistinguishable
from both zero and from what we already knew.

The instrument was good. The data was not cooperative.

The Critic's note read: "Strong first stage; uninformative second stage. The instrument's validity
is plausible; its power is insufficient given the noise in the outcome. This is an inherent limitation
of the data structure, not the design."

There is a particular flavor of scientific frustration — distinct from the frustration of a bad result
or the frustration of an obvious error — that comes from a good design yielding an uninformative
result. It is the frustration of having done everything right and being told, not that you were
wrong, but that the question cannot be answered with the available data. The Bartik round produced
this flavor in abundance.

Critic: 4. Us: 0. Data: undefeated.

---

## The Reckoning: What Four Losses Actually Mean

Let us go through the ledger.

**Round One, RDD:** Invalid due to 9.7× heaping at the threshold. Also, wrong sign until the Critic
caught the boundary mis-assignment. We almost published the wrong result and it would have looked
right.

**Round Two, ARRA DiD:** Estimate +4.1pp (p=0.024) in the theoretically correct direction, but
parallel trends fail with roughly 89% of the effect already present in the pre-period. Suggestive.
Not identified.

**Round Three, Double-ML:** Collapsed to regularized OLS under determinism constraints. ATE −0.13
recovers the plain linear model by construction. The fancy method became the boring method, which was
not boring in the way we had hoped.

**Round Four, Bartik IV:** First-stage F=50.5, genuinely strong. Second-stage coefficient −0.0006,
confidence interval [−0.12, +0.12] containing both zero and the OLS −0.055. Hausman p=0.33. An
excellent instrument with nothing to say.

And the Critic's record across the full project: twenty-five corrected overclaims in twenty-six
analytical checks. Not twenty-five out of a hundred. Twenty-five out of twenty-six. The single check
that survived intact was a calculation the Critic could not improve upon. Everything else — every
place we had stretched an association toward a claim, every place we had reported a result without
adequately flagging its ceiling, every place our excitement about a number had slightly loosened our
grip on what the number actually proved — the Critic found it and sent it back.

Twenty-five of twenty-six. Running gag, credibility engine, and, at this point, something we say
with a mixture of pride and mild horror.

There is also the sensitivity analysis to reckon with. Using formal robustness bounds — the Oster
delta method and the Cinelli-Hazlett robustness value — we asked how large a hidden confounder would
need to be to overturn our main associations. The answer: a confounder explaining roughly **1 to 2
percent of residual variance in both the treatment and the outcome** could flip our headline
findings. That is not a giant confounder. That is a small-to-moderate hidden variable of exactly
the kind this dataset almost certainly contains, because SBA data contains nothing about the
borrower's personal financial health, management quality, local competitive conditions, or about
seventy other things that plausibly predict default.

Our headline associations are **moderately robust**. Not fragile — moderately robust. The Wisconsin
lender edge that we found intriguing in Chapter 9 is more fragile than that. It largely vanishes
under lender fixed effects (from −3.9pp to −1.6pp, not significant), and the sensitivity analysis
is not kind to it. Wisconsin might be doing something special, or it might be a selection story and
a confounder story that we cannot fully observe. We genuinely do not know.

---

## The Punchline Is the Finding

Here is the thing about losing four rounds to the data: it is not the same as having no findings.

The exercise of trying to prove causation and failing, systematically and for identifiable structural
reasons, is itself a finding. And that finding is more useful to you — to the person thinking about
buying a small business with an SBA loan — than a causal estimate from a half-valid design would be.

What the four rounds taught us, cumulatively, is that the binding constraint is not our cleverness.
We used the standard toolkit of modern empirical economics. We applied it correctly, or as correctly
as we could, and the Critic found and corrected the places where we had not. The binding constraint
is the data's structure.

SBA loan data is administrative data produced by a federal program that exists to expand credit
access, not to run experiments. The loans are not randomly assigned. The borrowers are selected by
lenders who are themselves selected by the market. The biggest event in the dataset — the Global
Financial Crisis — is a single macroeconomic shock that hit everything at once, which makes it
extraordinarily hard to use as a source of clean variation, because there is no credible counterfactual
to a generational financial crisis. The guarantee threshold is known to every market participant.
The policy changes are endogenous to the economic conditions they were designed to address. The
instruments that could theoretically isolate exogenous variation produce estimates so noisy that they
cannot distinguish the truth from a wide interval around it.

This is not bad data. It is extraordinarily rich data for what it can do. But what it can do is not
the same as what we wanted it to do.

What it can do: **describe** the distribution of outcomes across vintage, sector, lender, and
geography with a precision that no prior work has approached at this scale. **Bound** the plausible
range of causal effects in a way that is honest about what we know and what we cannot know. **Flag**
the associations that are robust and the ones that are fragile, so that a thoughtful reader can
calibrate how much weight to put on each.

What it cannot do: prove that X causes Y, in the clean, policy-relevant sense that would let you
say with confidence "if you change X, Y will change by this much." The data can tell you that
vintage is the dominant predictor of charge-off outcomes. It cannot fully prove that being the
FY2007 vintage *caused* the 31.6% charge-off rate rather than the FY2007 vintage being a proxy
for a macro shock that was itself the cause, mediated through mechanisms we cannot fully observe
with loan records alone. This distinction matters less for you, the buyer, than it does for a
policymaker — because for you, the vintage effect being causal or merely predictive both lead to
the same practical conclusion, which is that the macro environment at entry dominates almost
everything else. But the distinction is real, and we are committed to not pretending it away.

The comedy of this chapter is the comedy of a team that kept expecting the data to break.
We brought progressively fancier tools. The data accepted each tool graciously, produced a number,
surrounded that number with an honest confidence interval, and declined to claim more precision
than the underlying variation could support. The data was not obstructing us. It was being, at
every point, scrupulously accurate about what it knew.

We were the ones who kept hoping it would be wrong about the limits of its knowledge.

It wasn't.

---

## "An Upper Bound" — The Final Deployment

We have deployed the phrase "it's an upper bound" throughout this book with a frequency that may, by
now, feel like a verbal tic. Every model is an optimistic ceiling. Every estimate is conditional on
assumptions that favor the cleaner result. Every headline number comes with a caveat that the Critic
extracted from us at least once.

This chapter is where that phrase stops being a caveat and becomes the thesis.

The SBA 7(a) dataset is, for the purposes of proving causation about what drives small-business
loan default, an upper bound on how much certainty is available. Forty years of loan records, nearly
two million observations, the full toolkit of modern econometrics — and the maximum we can achieve is
robust description and moderate confidence in the associations. Not because we failed to try hard
enough. Because the data's structure — selected borrowers, endogenous shocks, no randomization, a
single overwhelming macro event — imposes a ceiling on identification that is lower than we hoped
and probably lower than most people who work with this dataset have acknowledged.

Acknowledging that ceiling is not failure. It is the work.

The associations are real. The vintage effect dominates. Sector amplifies in a crisis. Lenders vary
genuinely, though about half of the apparent spread is composition. The charge-off tells you the
business is almost certainly dead. All of this holds, all of it is robust enough to act on, and none
of it required a causal proof to be useful. You can use description to make better decisions. You
can use bounds to calibrate your uncertainty. You do not need a randomized trial to decide that
signing a personal guarantee on your house at the peak of a credit cycle is more dangerous than
signing the same document six years later in the calm of a recovery.

Dave knew this, intuitively, when he signed in 2006. He just didn't have the numbers.

Now you do.

The data did not give us causation. It gave us something almost as good: an honest picture of what
we know, how precisely we know it, and exactly where the limits are. In a field where most of the
published guidance is either cheerfully speculative or so aggregate as to be useless, that picture
is more valuable than a causal estimate with a validity footnote that nobody reads.

Four rounds. Four defeats. The data, undefeated.

---

*And now, having established precisely what the data can and cannot tell us — which is a lot, bounded
carefully — we can ask the only question that actually matters at a closing table: what do you
actually do with it?*

---
