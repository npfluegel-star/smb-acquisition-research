# Chapter 8 — Did the Loan Tell the Truth?

---

Here is the thing we should have said in Chapter 1 and chose instead to mention quietly in the
introduction, in the spirit of covering our legal bases without actually making you worry: this
entire book rests on a single load-bearing assumption that we had not yet proven when we wrote it.

The assumption is this: a charge-off means the business died.

Every risk table, every vintage chart, every grim statistic about one-in-seven loans ending badly —
all of it implies that when a lender marks a loan charged off, the business behind that loan has
failed in some meaningful sense. That it stopped operating. That the owner who signed the personal
guarantee has, in some form, lost. That the charge-off is, more or less, a death certificate.

But a charge-off is not a death certificate. It is a lender accounting event. It is the moment when
a bank or credit union decides that a loan is unlikely to be collected and writes it down on its
books. The business might be dead. The business might also be stumbling along, still serving
customers, the loan simply having deteriorated past the point where anyone expected to see
repayment. These are related things. They are not the same thing.

If they are not close enough to the same thing — if significant numbers of charged-off borrowers
are actually alive and fine, just having stiffed the bank — then we have spent seven chapters
describing the wrong event. We have been measuring the failure of loans rather than the failure of
businesses, and the difference matters enormously to anyone who is trying to figure out whether to
sign what Dave signed.

So we went to check.

What follows is the story of how that checking went — which is to say, it went exactly as awkward
as you would expect for a team of researchers who designed a beautiful pilot study, collected
nine data points, and had to explain to an unsympathetic audience why nine data points were, in
fact, not quite enough.

---

## Act I: Wisconsin, or, the Most Confident We Have Ever Been About Nine Observations

The state of Wisconsin maintains a public business registry. So does every state, more or less, but
Wisconsin's is relatively clean and accessible, which is enough to make it attractive when you are
trying to match loan records to real-world business outcomes. We pulled a small sample of Wisconsin
borrowers from the SBA dataset — a mix of charged-off loans and paid-in-full loans — and tried to
find them in the state's registry of business entities. If a business was registered and dissolved,
that looked like failure. If it was still active, that looked like survival.

The results were, from a certain angle, spectacular.

Of the four charged-off Wisconsin businesses we matched, four were dissolved. Four out of four.
One hundred percent. Of the five paid-in-full businesses we matched, two were dissolved and three
were still active. The odds ratio came out to approximately nine — meaning that a charged-off
borrower was about nine times more likely to be dissolved than a paid-in-full one.

We had a moment. It was brief, but it was real. The odds ratio was nine. The direction was exactly
right. The intuition was confirmed. We immediately began drafting sentences about validation.

Then the Critic looked at the denominator.

Nine. The total sample was nine businesses. N equals nine. The Fisher exact test p-value — the one
that tells you whether your result is distinguishable from noise — came back at 0.43. Not 0.043.
Not 0.043 with a typo. Zero point four three. In statistics, a p-value of 0.43 means that if you
flipped a coin nine times, you would get a result this extreme nearly half the time by pure
chance. Our "spectacular" finding was, in the language of people who care about such things,
statistically indistinguishable from a coin flip.

The Critic called it a feasibility demo.

"A feasibility demo" is the polite way to say: you have established that it is possible to do this
analysis, not that you have done it. It is the analytical equivalent of running one mile and
announcing you have proven that marathons are completable. The direction might be right. The
methodology might work. The nine people you tested it on are not evidence.

We put Wisconsin in a drawer. We told no one about it. We went looking for a real sample.

---

## Act II: Florida at Scale

Florida was the obvious choice for reasons that anyone who has ever tried to incorporate a
business, dissolve a business, or do anything at all related to Florida business registration will
understand immediately: Sunbiz.

The Florida Division of Corporations — known to anyone who has spent time in it as Sunbiz —
maintains a database of approximately 12.6 million business entities, with status information that
is reasonably current and publicly searchable. Active, inactive, dissolved — the classifications
are there, and the underlying records go back far enough to be useful. Florida also has a large
enough population of SBA borrowers that matching at scale was actually feasible.

We pulled the Florida SBA borrowers from fiscal years 2010 and later — recent enough that we were
mostly dealing with formally registered entities rather than sole proprietors who might never have
appeared in a registry at all. That gave us nearly 22,000 borrowers: 2,765 charged-off and
19,122 paid in full.

We matched them to Sunbiz. The matching algorithm used business name and geography — with a
stricter tier that required both the name and the zip code to align, and a looser tier that allowed
somewhat more flexibility. We got 17,458 matched records out of the nearly 22,000 we started with,
a match rate of 79.8 percent.

The 20 percent we didn't match were mostly sole proprietors, name-change situations, or businesses
too small to have left a clean Sunbiz footprint. That's a real limitation we'll get to. But for
now, let's talk about the 17,458 we did match, because the numbers are not subtle.

Among the charged-off borrowers we matched: **80.3 percent had inactive business registrations.**

Among the paid-in-full borrowers we matched: **33.3 percent had inactive registrations.**

The odds ratio — the ratio of those odds — was **8.15**, with a p-value that the computer returned
as essentially zero. Not "very small." Not "less than 0.001." The p-value printed as zero because
the sample was large enough to make even a modestly-sized effect look like a natural law. We
ran the stricter name-plus-zip matching tier. The odds ratio climbed to **9.44**.

The Wisconsin hunch — the thing we had spent months trying to pretend we were not attached to —
had just been confirmed at approximately 1,900 times the sample size. The confidence interval
around the Wisconsin estimate had been so wide you could park a fleet of trucks in it. The
confidence interval around Florida was so narrow that the effect was not in any serious doubt.

We allowed ourselves a slightly longer moment this time.

But we weren't done, because one large result can always be a vintage artifact — maybe charged-off
loans just happen to be older, and older businesses are more likely to have inactive registrations
for entirely natural reasons, having nothing to do with loan performance. We sliced the data by
the year the loan was originated and looked at each vintage separately.

In the FY2011 vintage: **91 percent of charged-off businesses were inactive. 46 percent of paid
businesses were inactive.** In FY2015: **88 percent charged-off were inactive. 34 percent of paid
were inactive.** Every single vintage we checked showed the same pattern, in the same direction,
with roughly the same magnitude. This was not a loan-age artifact. This was a real relationship
between loan outcome and business status, and it held everywhere we looked.

The Wisconsin pilot had given us an odds ratio of nine and a p-value that meant nothing. Florida
gave us an odds ratio of 8.15 — almost identical — with a sample large enough to mean everything.
The consistency across those two results, separated by 1,900 observations, is the kind of thing
that makes researchers feel briefly, almost guiltily, like they have found something true.

---

## Act III: Texas, the Directional Corroboration That Comes With a Warning Label

Emboldened by Florida, we went looking for a third data point. Texas maintains a Franchise Tax
filer list — a compilation of business entities that are required to file annual franchise tax
reports with the state. It's not a complete registry of all Texas businesses; it's specifically the
list of entities that are active filers, which is a different and somewhat narrower thing. But
it's large, it's public, and Texas has enough SBA borrowers to give us a meaningful sample of
corporate entities.

We matched charged-off and paid-in-full Texas corporate borrowers to the active-filer list and
asked: what fraction of each group showed up as active franchise filers?

For paid-in-full borrowers: **12.2 percent appeared as active filers.**

For charged-off borrowers: **3.3 percent appeared as active filers.**

The odds ratio was **4.05**, with a p-value so small it barely deserves a decimal place — around
2.6 times 10 to the negative fifty-eighth power, in case you were wondering what statistical
certainty looks like when you have the right dataset.

Same direction as Wisconsin, same direction as Florida. The effect was real, it replicated, and
Texas made it three for three.

The Critic, who had been waiting patiently, now spoke.

The Texas result, the Critic explained, is an upper bound. And the Critic was right, because the
Critic is always right, which is why we keep them around even though it is an uncomfortable
experience.

Here is the problem with the Texas active-filer list: it is not a complete census of alive
businesses. It is a list of businesses that are filing franchise taxes. Small corporations in Texas
below certain size thresholds are exempt from franchise tax filing requirements entirely. And
charged-off SBA borrowers, it turns out, are systematically smaller than paid-in-full borrowers —
median loan amounts of around $150,000 for charged-off versus around $200,000 for paid. Smaller
loans, smaller businesses. Smaller businesses in Texas, more likely to be exempt from the filing
requirement. Which means that even a charged-off Texas business that is still alive and operating
may not appear on the active-filer list — not because it failed, but because it was always too
small to file.

This doesn't overturn the Texas result. The direction is almost certainly real. But the odds ratio
of 4.05 is probably inflated relative to what we'd find if we had a complete Texas registry — both
because some alive-but-small charged-off businesses are incorrectly excluded, and because the
matched population is already skewed toward larger entities. We can say confidently that Texas
points in the same direction as Florida. We cannot use Texas to independently quantify the
magnitude of the effect.

It's an upper bound. We keep saying this because it keeps being true.

---

## Act IV: The Market Benchmark (Where the Census Agrees With Us, Mostly)

There is one more piece of evidence that is worth laying out, because it comes from a completely
independent angle. The U.S. Census Bureau's Business Dynamics Statistics — the BDS — track
business formation and dissolution at the county level by year. If the charge-off proxy is real,
you'd expect to see some co-movement: years and places where businesses die at higher rates should
also be years and places where SBA loans charge off at higher rates.

We ran that analysis. Within a state, the non-GFC correlation between firm death rates and loan
charge-off rates produced a coefficient of **+0.22**, with a p-value of 0.004. The sign is right.
The relationship is there. It is not enormous — a lot of variation in charge-offs is not explained
by the aggregate firm-death rate — but it exists and it moves in the direction you'd expect from a
proxy that's doing its job.

Then the Critic pointed at the Great Financial Crisis.

The GFC years produce a co-spike in both metrics, which at first looks like more confirmation. But
look at the magnitude: SBA charge-offs in the crisis years multiplied by a factor of **3.06**.
Business deaths from the BDS only multiplied by **1.17**. SBA borrowers were far more cyclically
sensitive than the average business population — which makes sense, because SBA borrowers used
leverage, and leverage amplifies downturns. But it means the GFC co-movement is asymmetric in a
way that makes it less clean as validation. The charge-offs spiked far harder than business deaths
during the crisis. That tells you something about the cyclicality of leveraged small-business
buyers, not just about whether the proxy tracks reality.

Strip out the GFC crisis years and you get a cleaner, modest positive relationship that validates
the direction without overclaiming. We lean on the non-crisis coefficient of +0.22 and note that
the GFC co-spike, while not disqualifying, is asymmetric enough to deserve an asterisk.

The Critic put the asterisk there. We left it.

---

## The Verdict (Honest Version)

Here is what we know now that we did not know when we started.

A loan charge-off is a strong, empirically validated proxy for business inactivity among formally
registered entities. The Florida data established this at scale, with an odds ratio north of eight
that held across every vintage we examined. Texas corroborated the direction with statistical
certainty, even if the specific magnitude is an upper bound. The Census BDS benchmark moves in the
right direction in non-crisis periods. The Wisconsin pilot, which we are slightly embarrassed to
have published, at least pointed the right way with a sample of nine.

What a charge-off is not: a perfect indicator of literal business closure. The gap between "pretty
close" and "identical" shows up in a few specific ways, and we want to name them so you can
calibrate your own read of everything we've said in the preceding seven chapters.

First, "inactive" in a state registry is not the same as "definitively closed and gone." A business
can have an inactive registration because it missed a filing, changed its legal structure, converted
to a different entity type, or was administratively dissolved for a paperwork reason while still
technically operating. For most of the 80-percent-inactive charged-off borrowers in Florida, the
inactive status probably reflects real cessation — but not for all of them.

Second, the match rate of 79.8 percent means roughly one in five Florida borrowers didn't appear
in Sunbiz at all, and those unmatched borrowers skew toward smaller, less formally registered
businesses — including sole proprietors, DBA registrations, and businesses that may never have
had a formal entity. We have no idea what happened to them. We hope they're fine. Statistically,
some of them are probably not.

Third, the charged-off population at baseline was always more likely to contain distressed
businesses — that's partially what led to the charge-off in the first place. So the causation
here is not as clean as the correlation: we are partly confirming a relationship that is partly
tautological.

What we can say, without overclaiming: the data strongly supports treating a charge-off as a
meaningful signal of business distress and, in the large majority of cases, business inactivity.
Not a coroner's report. A strong, validated proxy. Close enough that seven chapters of analysis
are not measuring the wrong thing. Not so identical that every edge case resolves cleanly.

That is the honest answer to the question this chapter started with. It took three states,
nearly 22,000 Florida borrowers, one extremely awkward pilot study, and the Critic's relentless
refusal to let us round up.

We'll take it.

---

## The Cliffhanger That Brought Us Here, Resolved

Back in Chapter 2, when we were first introducing you to all the ways the data lies, we noted the
awkward fact at the center of this book: charge-off is not death. We told you we'd come back to it.
We said the answer was "pretty close." We left you hanging, with the structural support of the
entire analytical edifice left implicitly in question.

You now know what we found. The validation is real. The caveats are real. The proxy holds.

Which means the seven chapters that came before this one were measuring the right thing — imperfectly,
honestly, with appropriate caveats — and the seven chapters ahead of us can proceed on reasonably
solid methodological ground.

Which brings us, directly and somewhat uncomfortably, to Chapter 9.

If the loan tells the truth — if charged-off loans really do reflect businesses that stopped
working — then the ten-times spread we see across lenders becomes a very interesting problem.
Some lenders have charge-off rates around three percent. Others are pushing thirty. If that spread
is real, and if charge-offs are meaningful, then either some lenders are genuinely far better at
picking borrowers than others, or they are lending to systematically different populations, or
something stranger is going on.

We spent a long time trying to figure out which of those stories was true. The Critic made us
rewrite the answer twice. The result is not what the podcast would have you believe.

Turn the page.

---

*Florida Sunbiz matching note: business-name and geography matching was performed at two tiers
(name-only and name+zip), producing matched counts of 17,458 from a starting population of
approximately 21,887 Florida SBA borrowers (FY2010+). Match rate: 79.8%. Inactivity rates and
odds ratios reflect the matched sample only. Sole proprietors and DBA registrations are
underrepresented in the matched population. Wisconsin pilot: 9 matched borrowers (4 charged-off,
5 paid-in-full), Fisher exact p=0.43 — presented as a feasibility demonstration, not evidence.
Texas: active franchise-tax filer match; results treated as directional upper bound due to
size-based filing exemptions that disproportionately exclude smaller (charged-off) businesses.
All figures trace to §5 of the Book Bible.*
