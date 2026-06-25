# Chapter 9 — It's the Lender, Stupid (Or Is It?)

---

Every piece of buyer advice eventually gets around to the lender.

It is usually somewhere in the middle — after "hire a good lawyer" and before "negotiate the earnout
carefully" — and it is delivered with the confident authority that comes from having read the same
forum threads as the person you are advising. Pick a good SBA lender, the advice goes. Some are
much better than others. Do your homework. The subtext: this is one of the levers you actually
control, one of the places your judgment has a real return.

We believed this when we started, too. We even thought we had the data to prove it.

---

## The Spread That Looks Like an Answer

Here is what the raw numbers show.

Across the major SBA 7(a) lenders with enough volume to calculate a meaningful charge-off rate, the
spread is roughly ten to one. At the bottom — the enviable bottom — sits Live Oak Bank: a charge-off
rate of about 2.7 percent. At the top, in the place you do not want to be, you find Capital One and
Popular at around 31 percent, and Bank of Hope hovering near 30 percent.

Ten times. Two-point-seven versus thirty-one. That is not a rounding error or a sampling artifact.
That is a gulf so wide you could fit several average businesses — and their lenders' entire risk
management departments — inside it.

If you stopped reading here, the chapter writes itself. Pick Live Oak. Avoid Capital One. The spread
proves lender selection matters enormously, the forum threads are vindicated, and we all go home
feeling like we have learned something useful and actionable.

The problem is that we kept reading.

---

## The First Crack: Scale Goes the Wrong Way

Before we got to the composition question, we tripped over something simpler: the relationship
between lender size and lender quality is not what you would expect.

The intuition is natural. A lender that has written thousands of SBA loans has seen every kind of
borrower, every kind of sector implosion, every vintage of disaster. Experience should confer
calibration. The institutions that have been doing this the longest and at the highest volume should
be, by now, pretty good at it.

They are not. In fact, the reverse is true.

The highest-volume lenders — those with five thousand or more SBA loans in the resolved cohort —
charge off at a rate of 16.6 percent. That is worse than the overall average of 14.4 percent for
the full FY2000–2015 universe. The biggest shops, the ones with the most experience, the ones
running what amount to SBA loan assembly lines, are performing below the mean.

You can construct a story for this. High volume might require loosening credit standards at the
margin to keep the pipeline full. It might mean approving borrowers that a smaller, more deliberate
community lender would pass on. It might reflect the irony that being very good at originating SBA
loans has nothing to do with being good at selecting which borrowers survive. Whatever the
mechanism, the empirical fact is uncomfortable: experience, at the lender level, does not appear
to be safety.

The "experienced lender = safer bet" theory is dead. The data has, as is its habit, made us look
slightly naive for having believed it.

---

## The Too-Good-to-Be-True Twist

Now let us go back to Live Oak at 2.7 percent, because this is where the chapter gets interesting
in a way we did not initially appreciate.

Live Oak is a legitimate institution. It is not some fly-by-night lender. It built itself into one
of the dominant SBA shops in the country by focusing almost entirely on specific sectors — veterinary
practices, dental offices, funeral homes, a handful of others — and underwriting them with what
appears to be genuine industry expertise. The SBA lending world takes Live Oak seriously. We are not
about to tell you that their 2.7 percent charge-off rate is a fraud.

But the Critic — dry, merciless, constitutionally incapable of letting a flattering number pass
without interrogation — pointed something out.

Live Oak scaled fast and scaled recently. The mean approval year for Live Oak loans in the resolved
data sits at roughly FY2020. That is not a vintage in the resolved cohort at all; the FY2000–2015
resolved universe does not include FY2020 loans at any meaningful completeness. What this tells you
is that Live Oak's book is young. Very young. And loan charge-offs, as we established in Chapter 3,
are not evenly distributed across time. The cumulative incidence of default plateaus only around
year eight. The median time to charge-off, when a loan does fail, is about 51 months — over four
years. Loans that are three or four years old look, from the outside, exactly like loans that will
eventually pay off fine. Until they don't.

A lender whose average loan was approved around FY2020 has a portfolio that has not yet had time
to fully reveal its character. The charge-offs that a FY2020 cohort will eventually accumulate are,
for a lot of those loans, still somewhere in years four through eight of a timeline that has not
finished playing out. Live Oak's 2.7 percent does not mean that 97.3 percent of their borrowers
will pay off cleanly; it means that 97.3 percent of them have not charged off yet.

This is the same censoring skepticism we apply when a headline lender looks alarmingly high.
A lender with an old, seasoned book has had time to accumulate charge-offs on loans that were
always going to fail and have now had the years to do so. A lender with a young book has not. The
young-book lender looks great by this metric right up until it doesn't.

We are not saying Live Oak is bad. We are saying 2.7 percent is almost certainly not the right
number. It is an artifact of a young portfolio, not an established record of skill. The data is
flattering the new kid in the way the data always flatters the new kid — by measuring them before
they have had enough time to fail.

It's an upper bound.

---

## The Real Question: Skill, or Who They Lend To?

At this point, we had a ten-times spread that survived simple scale corrections but was already
leaking credibility at the edges. Live Oak's 2.7 was probably a young-book mirage. The biggest
lenders were underperforming despite their experience. The high-volume assembly lines were worse,
not better.

Which raised the obvious question: how much of the remaining spread is actually lender skill,
and how much is just lender composition — the sectors they specialize in, the vintages they
happened to be active in, the loan sizes they prefer?

The Critic made us rewrite the answer twice.

We ran a frailty decomposition — a variance partitioning exercise designed to ask how much of the
observed spread across lenders survives once you account for what they lent on. We looked at the
raw P10-to-P90 lender spread in the data, which runs at roughly 6.7 times. That is: a lender at
the 90th percentile of charge-off rates is experiencing about 6.7 times the charge-off rate of a
lender at the 10th percentile. That is a large number. That is the number the forum threads are
implicitly pointing at when they tell you to pick a good lender.

Now: how much of that 6.7 times is actually the lender?

Roughly 52 to 64 percent of the raw spread — depending on how you specify the model and whether
you weight by pseudo-count or exposure — is explained by borrower and loan composition. The sector
they specialize in. The vintage years when they were most active. The loan sizes they tend to write.
The geographic concentration of their portfolio.

What is left after you control for all of that is the genuine lender effect: somewhere in the range
of 3.1 to 3.4 times, not 6.7 times.

Three-point-something is still real. Three-point-something is still meaningful. We are not here
to tell you that lender choice is irrelevant. But it is roughly half the story that the raw spread
makes it look like. The other half is not the lender doing something brilliant or something stupid
with identical borrowers — it is the lender choosing borrowers that were likely to succeed or fail
for reasons largely independent of anything the lender did.

There is one more wrinkle on this, which the Critic also made us include. The lender effect is
exposure-weighted, and the exposure is deeply concentrated: the top one percent of lenders hold
roughly 65 percent of the total loan volume. So when we talk about the "lender spread," we are
talking, in practical terms, almost entirely about the giants. The headline story of lender risk is
really the story of a handful of high-volume institutions whose portfolio composition explains most
of what looks like skill or its absence.

---

## The Wisconsin Case Study (and Why It Disappears)

We had been particularly interested in Wisconsin. Not for any sentimental reason, but because the
numbers kept flagging it.

Wisconsin's ten-year cumulative incidence of charge-off is 8.1 percent. The national benchmark for
the FY2000–2015 cohort sits at about 12.7 percent. A four-point-six percentage point gap. That is,
on its face, a substantial outperformance.

And when you look at the Wisconsin lender landscape, it seems to tell a coherent story. The market
is genuinely unconcentrated — the HHI (Herfindahl-Hirschman Index) for Wisconsin SBA lending is
0.039, well below the US median of 0.064. That means no single lender dominates; the market is
served by a collection of smaller, community-oriented banks and credit unions. Institutions like
Bank First, with a charge-off rate of 3.4 percent, and Summit Credit Union at 4.0 percent.
Conservative community banks, relationship-driven underwriting, a market structure that has not been
taken over by the highest-volume assembly-line shops.

The narrative assembled itself almost too neatly. Wisconsin's low charge-off rate reflects
its unconcentrated market of community lenders who underwrite carefully and know their borrowers.
That is a satisfying story. It is the kind of story that makes the forum threads' advice feel
intellectually grounded.

The Critic ran the lender fixed effects.

Under lender fixed effects — a model that controls for which institution made each loan, so you are
effectively comparing outcomes across loans within the same lender rather than between lenders —
Wisconsin's apparent advantage shrinks from minus 3.9 percentage points to minus 1.6 percentage
points, and the residual is not statistically significant.

The Wisconsin edge largely vanishes. What looked like a state-level story — conservative culture,
unconcentrated market, community-banking philosophy producing structurally better outcomes — was
mostly a lender-composition story. Wisconsin happened to have the kinds of lenders that, for
reasons not fully separable from the borrowers they chose, produced lower charge-off rates.
Once you hold the lenders constant and ask whether Wisconsin borrowers perform better than otherwise-
identical borrowers at the same lenders, the answer becomes: probably, a little, but we cannot
confidently say so.

Bank First's 3.4 percent is real. But how much of it is Bank First, and how much of it is the
particular set of Wisconsin businesses that Bank First chose to lend to, and how much of that
choice reflected Wisconsin's idiosyncratic borrower mix rather than Bank First's underwriting
genius? The decomposition suggests we cannot cleanly separate those things. The state's apparent
edge is fragile in exactly the way the Critic's sensitivity bounds predict: a confounder explaining
even a small fraction of residual variance in both the treatment and the outcome can overturn it.

Wisconsin is not a fraud. The 8.1 percent is real. But it is largely a lender story, and the
lender story is largely a composition story. Turtles all the way down.

---

## What You Actually Learn From This

Let us be precise about what the data has actually established, because the chapter could read as
a long exercise in snatching away useful advice, and we want to resist that conclusion.

First: lender choice matters. The genuine lender effect — after stripping out composition — is
still somewhere between 3.1 and 3.4 times the P10-to-P90 spread. That is not zero. If you are
choosing between lenders at the two extremes of that distribution, you are making a decision that
has real consequences for your probability of surviving the loan.

Second: the headline charge-off rate is a terrible guide to that decision. Young books flatter.
Old books drag. A lender with a portfolio concentrated in FY2005–2009 vintages was going to have
a bad headline rate because FY2007 alone charged off at 31.6 percent and the GFC cohort more
broadly ran a ten-year cumulative incidence of 21.6 percent — and none of that reflects anything
the lender did, it reflects when the loans were made. Similarly, a lender whose rapid growth
produced a FY2020-heavy portfolio looks excellent on charge-offs because its loans are too young
to have reached the part of their life where the failures accumulate. The raw rate is, as a
selection tool, somewhere between useless and actively misleading.

Third: the durable signal, once you strip away the composition noise, is the distinction between
community and regional lenders on one end and the highest-volume national assembly lines on the
other. The five-thousand-plus-loan shops charge off at 16.6 percent, above the already-sobering
average. The community banks in unconcentrated markets — even controlling for borrower composition
to the extent we can — perform better. Not magically better. Not Live-Oak-at-2.7-percent better,
because that number is not what it claims to be. But better in a way that survives at least some
of the specification checks.

The forum threads were not entirely wrong. They were just pointing at the right conclusion with
the wrong evidence. "Pick a good SBA lender" is reasonable advice. "The lender with the lowest
published charge-off rate is the good SBA lender" is not.

---

## The Deeper Caveat (Which Is Also the Setup for the Next Chapter)

Here is where we need to come clean about something.

Even the genuine lender effect — the bounded 3.1-to-3.4 times that survives composition controls —
is not cleanly identified as skill. It might be skill. It might also be the lenders' ongoing ability
to attract the kinds of borrowers who are likely to succeed for reasons the model cannot fully
capture. A lender that has built a reputation for conservative underwriting, that turns down the
marginal deal, that charges higher fees that self-select for slightly better-capitalized borrowers —
that lender will look good on the outcome metric in a way that mixes underwriting ability with
borrower-selection ability with borrower self-selection, and we cannot reliably separate those
channels.

We can say: after controlling for observable composition, the spread is roughly 3-to-1, not 7-to-1.
We cannot say: the remaining 3-to-1 is the lender doing something that a different lender would
have failed to do with the same borrower in the same sector in the same year. To make that
claim, we would need something that looks like a natural experiment — a random assignment of
borrowers to lenders, or a sharp discontinuity in lender access at some threshold we can exploit.

We went looking. We tried. And this is where the chapter needs to end with a tease rather than a
conclusion, because what happened when we went looking for clean causal identification of the
lender effect is the same thing that happened when we went looking for clean causal identification
of every other effect in this dataset.

Every time we tried to turn one of these associations into causation, we lost.

Not because the associations are fake. The lender spread is real. The composition adjustment is
real. The 3.1-to-3.4 times genuine effect is our best estimate. But "our best estimate" and
"we have proven this is causal" are different sentences, and the Critic — twenty-five of
twenty-six, merciless, never wrong about this — kept reminding us of the difference.

How exactly we lost, and what it looks like when a research team with good intentions and a very
large dataset keeps getting humiliated by causation's standards of proof: that is the subject of
Chapter 10.

The data, for what it is worth, remains undefeated.

---

*A note on lender names: Live Oak Bank, Capital One, Popular, Bank of Hope, Bank First, and Summit
Credit Union are real, named, public-record entities used in their capacity as SBA lenders in the
FOIA loan data. Charge-off rates and volume statistics are drawn from the resolved FY2000–2015 SBA
7(a) cohort (N=815,101). All figures trace to the Number Palette in the BIBLE or to the frailty
decomposition and fixed-effects analyses described in FINDINGS.md. No individual borrower is named
or identifiable.*
