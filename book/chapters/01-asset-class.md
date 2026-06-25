# Chapter 1 — The Asset Class Nobody Priced

---

Go to Twitter — or X, or whatever it's calling itself by the time you read this — and search for
"buy a boring business." Give yourself twenty minutes and a strong cup of coffee, because you are
about to discover an entire subculture you may have walked past without noticing.

There are accounts with hundreds of thousands of followers describing their journey to freedom
through acquiring a small HVAC company in the Midwest. There are podcasts — good ones, popular ones,
with polished production and smart guests — devoted entirely to the craft of finding, buying, and
operating small businesses whose owners are, to be precise, old and tired and without a succession
plan. There are online courses. There are cohorts. There are masterminds. There is an entire
vocabulary — "search fund," "ETA," "main street deal," "seller financing," "SDE multiple" — that
would have read as gibberish to you fifteen years ago and now functions as fluent in a community of
tens of thousands of people who have decided that the path to financial independence runs through a
tire shop or a dog groomer or a regional pest control company rather than through tech equity or index
funds or real estate.

The energy is real. The enthusiasm is not manufactured. The wave is genuine: the American baby boom
produced roughly 76 million people, a significant fraction started businesses, and a significant
fraction of those businesses will need new owners in this decade. The transfer-of-wealth math is
staggering. The ecosystem has grown up to serve this moment. Books are written. Deals are done.
People quit corporate jobs and buy plumbing companies and send newsletters about it, and the
newsletters are good.

Here is the thing, though. Here is the part the ecosystem has somehow omitted.

Nobody has actually priced this asset class.

Not "priced" in the hand-wavy sense of "someone has a rough idea." Priced in the actuarial sense:
built the mortality table, estimated the distribution of failure timing, measured how much the outcome
depends on when you entered versus what you entered, done the severity math, decomposed the lender
spread, run the stress test, and told you what return you should demand before signing what Dave
Brennan just signed. The infrastructure that exists for every other investable asset class in the
world — that table of base rates and conditional probabilities and benchmarked return requirements —
simply does not exist for small-business acquisitions.

This is a remarkable omission for something this big.

---

## Why Nobody Built the Table

The absence of rigorous actuarial work on small-business acquisitions is not accidental. It is the
product of three structural features of the market that would make any data scientist wince.

**The market is fragmented and private.** A corporate acquisition gets reported. A real estate
transaction creates a deed. A public-equity trade generates a timestamp and a price. A guy buying a
pool-cleaning route in Scottsdale for $180,000 with an SBA loan and a handshake generates a loan
record in a government database and then disappears into five years of early mornings and customer
disputes that nobody outside the business ever observes. Hundreds of thousands of these transactions
happen. Almost none of them produce public price or outcome data.

**Equity returns are invisible.** Even for the deals that do leave a trail, what we can see is the
debt side. Whether the buyer made money — whether Dave came out ahead after servicing eleven-and-a-
half percent interest for seven years and then sold at a reasonable multiple — is information that
lives in a seller's head, a broker's file, and possibly a tax return that is not public. The equity
story is, with narrow exceptions, simply not recorded anywhere accessible. This is the first of what
we are going to call the three ceilings of this analysis, and we are placing it in neon here at the
start of the chapter because we will bump into it repeatedly: we can tell you about the loan; we
cannot tell you about the equity.

**The one big public dataset is ugly.** The SBA does release loan-level FOIA data — approximately
1.95 million 7(a) records and another 227,000 or so 504 records, going back to FY1991. In principle,
the closest thing to a census of SBA-backed acquisitions ever assembled. In practice, formatted in a
way that suggests the schema designer had a grudge against analysts. Status codes do not match the
SBA's own dictionary. The `term_months` field — all of Chapter 2 is about this — contains
information only knowable after a loan resolves, making it a spectacular trap for anyone building a
predictive model. Geographic fields are inconsistent across vintages. Nobody wanted to wrangle it.
So nobody did. And so the mortality table does not exist — until, more or less, this book.

---

## Two Worlds, No Bridge

The vacuum is not merely a data problem. It is a cultural one.

There are two communities that are, in theory, the natural candidates to produce this work.

The first is academic economics. There is a rich literature on firm dynamics — business birth and
death rates at the sector and regional level. The Census Bureau's Business Dynamics Statistics tracks
firm entry and exit with admirable granularity. The field has produced genuinely important findings
about how economies absorb shocks. Almost none of it is interested in the individual acquisition.
It counts establishments at the ZIP code and sector level, talks about annual exit rates as smoothed
aggregates. The unit of analysis is the cohort, the region, the industry — not the person at a
closing table deciding if a Tampa landscaping company is worth two hundred thousand dollars secured
by their house.

The second community is the ETA and search-fund world. The Stanford GSB has tracked search-fund
returns for decades, showing median pre-tax IRRs in the roughly 30-to-35 percent range for the
structured search process. Serious practitioners build serious models. But the ETA world, almost
uniformly, studies its own selected population — the trained institutional searcher, who is a tiny
and unrepresentative slice of everyone who signs an SBA loan. It does not ask what the base-rate
failure probability is for the population Dave belongs to. It does not build the actuarial table.

The academic world won't lower its unit of analysis to the individual deal. The practitioner world
won't raise its sights to the unselected population. The gap in the middle is where Dave lives.

---

## The 1.95 Million Loan Laboratory

Into this gap: a FOIA request, a lot of data cleaning, and the recognition that what we were looking
at was not just a government spreadsheet.

It was the closest thing to a mortality table for small-business acquisitions that exists anywhere.

Let us be precise about what the dataset contains, because precision here matters enormously and
we have learned — the hard way, in ways we will explain starting in Chapter 2 — that this data will
punish you for being sloppy.

The full SBA 7(a) universe covers approximately 1.95 million loan records, FY1991 to the present.
Layered on top are approximately 227,000 504 program loans. The 504 program funds commercial real
estate and major equipment — different mechanics, different borrower profile, broadly similar charge-
off behavior (somewhere between 12.4 and 15.7 percent depending on how you classify certain
liquidation payoffs, comparable to the 7(a) figure). For our core analysis, we work with the 7(a)
loans, because they are more common in acquisition financing and produce a larger, more consistent
resolved cohort.

The resolved cohort — loans that have reached a terminal status, paid in full or charged off — is
where the mortality table lives. For 7(a) loans originated in FY2000 through FY2015, we have 815,101
loans with known outcomes. That is a number worth sitting with. Not 8,000 transactions. Not 80,000.
Eight hundred fifteen thousand loans, each one a bet somebody made on a small business, each one now
resolved in one of two directions.

Of those 815,101 loans, 14.4 percent charged off.

That is the headline. One in seven, roughly, at the overall rate. When you correct for the loans
that were still live at the end of the observation window and hadn't yet had enough time to fail —
a statistical adjustment called censoring correction, applied because some loans close late and
their eventual failures haven't all happened yet — the lifetime estimate drops slightly, to 13.5
percent. Eight-point-three percent had charged off by year five. Twelve-point-seven percent by year
ten. The failure curve flattens around year eight: if you make it to your eighth anniversary without
a charge-off, you are almost certainly going to pay off.

Now compare that 14.4 percent to what you have probably been told. The classic statistic, repeated
with remarkable durability in the business press and in casual conversation, is that "90 percent of
small businesses fail in the first year" or "50 percent fail in five years" or various other
formulations that sound specific but are applied so loosely that they have long since detached from
any particular data source. The SBA 7(a) population is not the universe of all small businesses —
we will come to that caveat shortly — but 14 percent over the life of the loan is a very different
number from 50 percent in five years.

And that 14 percent is not evenly distributed.

---

## What the Mortality Table Can Read

Here is what makes this dataset extraordinary, and what separates it from any other lens we have on
this market: we can slice the failure rate along multiple dimensions simultaneously, at a sample size
large enough to take seriously.

We can see the **vintage**. We know what year the loan was originated, which means we know what
economic environment the borrower walked into. This turns out to matter in ways that make almost
everything else look trivial — but we are saving that for Chapter 4, because it deserves its own
reckoning.

We can see the **sector**. We know the NAICS code — the industry classification — of the borrowing
business. Not at the resolution we would ideally want, but at enough granularity to ask whether, for
instance, restaurants really fail more than hardware stores (answer: no), or whether mortgage brokers
funded on SBA loans are a special category of catastrophic (answer: yes, grotesquely so, 39 percent
charged off, and we will revisit that number in Chapter 5 with the combination of horror and
satisfaction it deserves).

We can see the **lender**. Every loan record carries the name of the financial institution that
originated it. This means we can compare lender charge-off rates directly — and we do — and find a
roughly ten-times spread between the best and worst performers. We can also, crucially, decompose
how much of that spread is genuine underwriting skill and how much is the composition of who each
lender chose to serve. The answer to that decomposition, we will tell you now for free, is
"frustratingly, a lot of it is composition" — but not all of it. Chapter 9.

We can see the **geography**. State-level at minimum, sometimes finer. We know that Florida, Arizona,
Nevada, and California — the so-called sand states — had catastrophically elevated charge-off rates
in the financial crisis, adding roughly 14 percentage points relative to calmer markets. We know what
Wisconsin looks like versus the national average and why the Critic made us spend three weeks
figuring out if that gap was real.

We can see the **timing of failure**. Not just whether a loan charged off, but roughly when — and the
when matters for understanding what kind of mistake produces a failure. The median time from
origination to charge-off in our data is approximately 51 months, about four and a third years. The
median time to successful payoff is 70 months, just under six years. You find out, in other words,
earlier than you might hope whether you have made a mistake — and the knowledge, when it comes, tends
to come in the fifth year of ownership, which is usually about the time you have convinced yourself
you know what you are doing.

This is the mortality table. It is incomplete in ways we will get to. But it exists, and it is the
first time, as far as we can determine, that anyone has assembled it from the full loan universe
rather than from selected samples or aggregated summaries.

---

## What the Mortality Table Cannot Read

We are constitutionally required — the Critic would accept nothing less — to spend equal time on
what this dataset does not give us.

**Ceiling one: no equity returns.** We cannot see what Dave made. We can see that his loan charged
off, if it did. We cannot see whether, before the charge-off, he paid himself a comfortable salary
for four years and extracted enough value to have net-positive outcomes despite the default. We
cannot see Maria's exit multiple when she sells Gulfview in 2019. When we build the return model in
Chapter 7 — and we do build one, a carefully constructed scenario model we call C5 — we are doing
exactly that: building a model. The equity returns in Chapter 7 are a model output, not a
measurement. They are an optimistic ceiling. We will not stop saying this.

**Ceiling two: charge-off is not a death certificate.** When a lender charges off a loan, they are
making an accounting decision. They are deciding that this asset is unlikely to be collected and that
it should be written down. This is related to — but not legally, definitionally, or empirically
identical to — the underlying business having stopped operating. A business can fail and its loan
gets paid off by asset sales. A business can continue operating in some form even after its loan has
charged off. The mapping from loan event to business event is close but not perfect, and in Chapter 8
we will do the actual empirical work to quantify how close. Spoiler: using business registry data
from Florida, we found that among nearly 22,000 FL borrowers we could match to state records, 80.3
percent of charged-off loans came from businesses that were inactive, compared to 33.3 percent of
paid-in-full loans. That gap — an odds ratio of about 8 — is the empirical basis for treating charge-
off as a meaningful signal of business failure. But "meaningful signal" and "definitional identity"
are different things, and we will not confuse them.

**Ceiling three: SBA borrowers are not all small-business buyers.** The population we are studying
is a selected group. They applied for an SBA loan and were approved. This is not a random sample of
people who decided to buy a small business. It is a sample of people who had the sophistication to
navigate a federal loan program, the creditworthiness to pass underwriting, and the business plan
that a lender looked at and decided to fund. On every dimension that correlates with business success
— financial literacy, access to advisers, quality of diligence — SBA borrowers are probably better
than the median small-business buyer. Which means our 14.4 percent charge-off rate is almost
certainly lower than the true failure rate for the unselected universe of all small-business
acquisitions. Our table is a lower bound for the asset class. The real world is worse.

Three ceilings, laid out in order. You now know exactly what we can and cannot tell you from this
data, before we have told you anything interesting at all.

---

## The Absurdity at the Center of It

Step back for a moment and appreciate what we are describing.

An ecosystem — courses, podcasts, gurus, newsletters, conferences — has grown up to help people
deploy what may be the largest private capital transfer in American history, the great boomer
business handoff, involving hundreds of thousands of transactions over the next decade. People are
making decisions of genuine magnitude: personal guarantees on their houses, retirement savings as
equity, years of their professional lives.

And the base-rate actuarial table — the document any insurance underwriter, any bank risk officer
would demand before pricing a portfolio of these bets — has never been built.

The gap has consequences. Dave did not know, when he signed in 2006, that FY2007 would become the
worst vintage in the dataset — that 31.6 percent of loans from that era would charge off, that the
Gulf Coast real estate markets his landscaping clients depended on were about to produce years of
canceled maintenance contracts and underwater homeowners who could not afford to have anyone cut
their grass. He did not know that vintage explains roughly twelve times more of loan-level charge-off
variance than sector. He did not know the mortality table. Nobody had written it.

Maria Reyes — a composite, illustrative, stitched from the same medians as Dave, buying the same
hypothetical Gulfview Landscaping in the same city at the same multiple in 2012 — also did not know
the mortality table. But it was kinder to her vintage. Calm-era loans charge off at roughly five to
seven percent. She was betting into a period when the odds were significantly in her favor, and the
odds being in your favor is not a small thing. It is, as we will show in Chapter 4, very nearly the
whole thing.

---

## The Promise of This Book

We have the table. It is imperfect. It is bounded by the three ceilings. It is an upper bound on
true asset quality, not a lower bound. It is a lens on the debt outcome, not the equity return. It
covers the selected SBA population, not the full market.

And it is, despite all of this, the best actuarial document on small-business acquisitions that
exists. We say that not as a brag — it is both true and a somewhat melancholy statement about the
state of knowledge in this space — but as a framing for everything that follows. When we quote a
number in this book, that number is real, traceable, and bounded. When the finding is an upper
bound, we say so. When the Critic caught us overclaiming — and the Critic caught us 25 times out of
26 — we fixed it and told you what the corrected version says.

Here is what the table will show you, assembled across the next ten chapters: an overall charge-off
rate of 14 percent that conceals extraordinary variation by vintage; a sector effect that is real
but dwarfed by timing; a severity structure that inverts the frequency ranking; a lender spread that
is partly skill and mostly composition; a return model that ranges from legitimately attractive to
below index-fund level depending almost entirely on the macro environment you walked into; and, at
the end, the most honest description of causality you will find in any business book, which is that
we tried hard to establish it and largely could not.

The table is an honest document. Honesty is, it turns out, harder to find than a good podcast, and
more useful.

Chapter 2 is where we meet the Data. And the Data would like to show you something amazing.

---

*Note on composites: Dave Brennan and Maria Reyes are illustrative composites, not real people,
built from the loan-level medians of SBA 7(a) transactions in their respective eras. Their
transactions are not real transactions. All statistics, percentages, and counts cited in this chapter
trace to the SBA FOIA 7(a)/504 loan records or to the analyses described in this book. When we say
a number, we mean it.*
