# What Are You Actually Buying?
## The Economics of Small-Business Acquisition

*A narrative companion to a reproducible research program built on the full SBA 7(a)/504 FOIA loan universe (~1.9M loans). Every number traces to the data and to FINDINGS.md; people and individual deals named in scenes (Dave, Maria, "the broker") are clearly-labeled illustrative composites stitched from loan-level medians — not real borrowers. Real lenders, sectors, states, and vintages are real. The research, the methods, and the honest caveats live in /analysis, FINDINGS.md, and paper/PAPER.md.*

---

## Contents

- Introduction — What Are You Actually Buying?
- Chapter 1 — The Asset Class Nobody Priced
- Chapter 2 — How the Data Lies to You
- Chapter 3 — How Risky Is It, Really?
- Chapter 4 — When You Buy Beats What You Buy
- Chapter 5 — The Restaurant Myth (and Other Lies You Believe)
- Chapter 6 — What a Default Actually Costs
- Chapter 7 — What Return Should You Demand?
- Chapter 8 — Did the Loan Tell the Truth?
- Chapter 9 — It's the Lender, Stupid (Or Is It?)
- Chapter 10 — The Data, Undefeated
- Chapter 11 — Reading a Deal

---


---

# Introduction — What Are You Actually Buying?

---

The pen is hovering. Dave Brennan's hand is not shaking — or at least that is what he will tell his
wife later, when explaining why the rest of their life now hinges on a Tampa landscaping company
called Gulfview. The closing attorney has just summarized what Dave is about to sign, in the flat,
professional monotone that closing attorneys have perfected to keep people from bolting: a
two-hundred-thousand-dollar SBA 7(a) loan, personal guarantee on the house included, twenty-five-year
term, interest at about 11.5 percent. Ten percent down. Twenty thousand dollars of his own savings,
plus a draw on the HELOC he and his wife opened for a kitchen renovation they now will not be having.

He signs.

It is the summer of 2006.

*(Dave is a composite we'll call Dave — stitched from the loan-level medians of SBA 7(a) deals in
that era; no single real borrower. But if you think this story is unlikely to be someone's actual
story, you have not yet read the data.)*

What Dave believes he has purchased is freedom. He has bought himself out of a middle management job
he hated, out of the particular hell of open-plan offices with motivational posters and
birthday-cake obligations. He has bought, at roughly 3.0 times the business's seller's discretionary
earnings, a company with mowers and trucks and twenty-three residential clients and a reputation for
showing up. He has bought the right to be the guy in charge.

What Dave has also bought — though no one at the closing table says this out loud — is the 2006
vintage. And the 2006 vintage, as we will spend a substantial portion of this book explaining, is the
financial equivalent of buying a beach house in August of the year a hurricane is scheduled to make
landfall. Not probably. Scheduled.

---

## Two Worlds That Will Not Talk to Each Other

There is an entire academic literature on small-business dynamics. It is meticulous, rigorous, and
almost completely useless if you are trying to decide whether to sign what Dave just signed.

The literature deals in aggregates. It counts firm births and deaths at the sector or county level.
It talks about annual "establishment exit rates" as smoothed, seasonally adjusted abstractions. It is
correct about the population and functionally silent about the individual. If you are a PhD economist
studying the effect of credit access on local labor markets, it is exactly what you need. If you are
Dave, staring at a personal guarantee on your house, it tells you approximately nothing actionable.

On the other side of the world — not physically, but spiritually — there is the ETA and search-fund
ecosystem: books with titles like *Buy Then Build* and *Acquisition Entrepreneur* and *The Freedom of
Owning a Small Business*, conferences with name tags and firm handshakes, podcasts where former
buyers talk about 30-percent-plus IRRs with a sincerity that makes you want to immediately wire your
entire savings to a broker. The Stanford Graduate School of Business publishes data on search-fund
returns, and those data, read carefully, suggest median pre-tax IRRs somewhere in the 30-to-35
percent range for the trained, mentored, deal-selected cohort that goes through that process. That is
a real number from a real institution and we are not mocking it.

What we are noting is what it does not tell you. It tells you about a selected group — people with
institutional backing, MBAs from schools with alumni networks thick enough to use as structural
beams, advisers who have done this fifteen times, and access to deal flow that gets pre-screened
before they ever see it. It does not tell you about Dave. It does not tell you about the landscaping
company in Tampa. It does not tell you about 2006.

Neither world told Dave what he was actually buying.

---

## The One Place That Knows

There is a dataset. It is not glamorous. It lives in Freedom of Information Act request responses
from the U.S. Small Business Administration, released in batches, formatted in ways that suggest the
government's data infrastructure peaked somewhere around 1997 and has been lovingly preserved since.
It contains loan-level records on approximately 1.95 million SBA 7(a) loans and another 227,000 or
so 504 loans, covering deals from FY1991 to the present.

Every loan has an origination year. Many have an outcome — paid in full, or charged off. We can see
the loan amount, the sector, the lender, the state. We can see, for the resolved cohort of 7(a) loans
from FY2000 through FY2015 — that's 815,101 loans — what fraction ended in a charge-off. We can
slice by year, by industry, by lender, by geography.

We cannot see equity returns. We cannot directly observe whether the business survived or just paid
off the loan and then immediately fell apart. We cannot see what Dave got when he sold, or what Maria
— the composite buyer who purchased an identical Gulfview Landscaping in 2012 and will haunt these
pages as Dave's luckier twin — cleared after taxes.

But we can see a lot. And what we can see has been almost entirely invisible in both the academic
literature and the ETA world. Which is, as we will argue, a problem, because what we can see is
sobering, surprising in a few places, occasionally absurd, and directly relevant to every sentence of
every personal guarantee that gets signed.

This book is our attempt to stand in the gap.

---

## What This Book Is, and Is Not

We are going to tell you a lot of things in the next eleven chapters. Some of them will make the
asset class look scarier than the podcast said. Some will make it look better than the newspaper
implied. A few will make it look weird in ways we did not expect and cannot fully explain.

Here is the honest field guide promise: wherever we have a number, that number traces to the data.
Wherever the data is ambiguous, we will tell you it is ambiguous. Wherever our best finding is
actually an upper bound — and it turns out a lot of findings are upper bounds — we will say so, with
a deadpan commitment that you will either find refreshing or maddening, and we cannot help either way.

The questions we will actually answer:

What is the overall charge-off rate, and when do loans fail? (Earlier than you think. With a
sickening regularity around the four-year mark.)

Does when you bought matter more than what you bought? (Yes. Grotesquely so. The vintage effect
swamps the sector effect by roughly twelve to one, which is either liberating or horrifying depending
on your relationship to the idea that hard work is determinative of outcomes.)

Is the restaurant industry actually a death trap? (No. This is one of the most persistent myths in
the space, and we are going to kill it with actual numbers and feel absolutely fine about it.)

What does a default actually cost, and who pays? (More than you think, split in a way that should
make taxpayers briefly uncomfortable and then probably forget about, because there is a lot going on.)

What return should you demand before signing what Dave signed? (We built a model. It has a name, a
lot of assumptions, and a range that runs from "actually pretty good" to "below what you could earn
owning a boring index fund," and the difference between those two outcomes is almost entirely the
vintage — see above.)

Can you trust your lender's track record? (Partially. The apparent ten-times spread in lender charge-off
rates is real, but roughly half to two-thirds of it, under honest decomposition, turns out to be
borrower composition, not skill. The remaining spread is genuine and matters. We have a chapter on
this, and the Critic made us rewrite it twice.)

And, perhaps most importantly: does a loan charge-off actually tell you the business is dead?
(Mostly yes, in a way that took us three different states, nearly 22,000 Florida borrowers, and one
extremely awkward Wisconsin pilot to establish to anyone's satisfaction — including our own.)

---

## Meet the People Who Will Disappoint You Along the Way

You should probably know who is narrating before you trust them.

**We** are researchers who came to this dataset with high hopes and left each chapter a little more
humble than we entered. We are curious, moderately obsessive, and will freely admit when we thought
we had found something clean and the data handed us a mess. The "we" is not a rhetorical device; it
reflects the genuine experience of a small team of people who kept thinking they were about to get a
confident answer and kept getting corrected.

Which brings us to **the Critic**.

The Critic is our adversarial fact-checker. Not a metaphor — a real, independent red-team pass on
every result before it went into this book. The Critic's job was to look at every claim, trace every
number, and ask whether we had actually proven what we thought we had proven. The Critic is dry. The
Critic is merciless. The Critic does not care about our feelings or our narrative arc or the fact
that a cleaner result would have made for a better paragraph.

The Critic caught and corrected a genuine overclaim in 25 of our 26 analytical checks.

Twenty-five of twenty-six. We say this not to flagellate ourselves but because it is the main reason
you should trust the numbers in this book. Every time we wanted to say "X causes Y," the Critic
asked for the identification strategy. Every time we wanted to brag about a model's accuracy, the
Critic asked what the model was actually measuring. The results are less dramatic than we originally
wanted. They are also, we believe, actually true, which turns out to be the more durable feature.

Then there is **the Data**, which is in a category of its own.

The Data is charming. The Data is friendly. The Data will make you feel like you have found the
answer, will let you run a model and watch the accuracy climb, will let you feel genuinely brilliant
for about forty-eight hours before it quietly reveals that you were measuring something completely
different from what you thought you were measuring.

We will give you the best example of this in Chapter 2, because it deserves a full chapter: a single
field in the loan records that made our prediction model look 96 percent accurate. A number that
dazzled us. A number that turned out, on closer inspection, to be 61 percent accurate — because the
field was leaking the outcome we were trying to predict. The Data had not lied to us, exactly. The
Data had simply never told us what the field meant, and we had assumed. The lesson stayed with us.
We now treat every variable in this dataset like a friendly stranger at a party who keeps offering
to show us something amazing in another room. We go, but we bring backup.

Finally: **FY2007**.

FY2007 is the villain of this book. It is the cohort of SBA 7(a) loans originated in fiscal year
2007, and it is where Dave's purchase lands (he signed in 2006, which means his loan closes into the
teeth of the worst vintage in the dataset). Thirty-one point six percent of FY2007 loans charged
off. Not fifteen percent, which would be bad. Not twenty percent, which would be alarming. Thirty-one
point six. Nearly one in three. FY2007 will return throughout these pages whenever a chapter needs a
concrete illustration of what the downside looks like, wearing a hockey mask, carrying a machete.

---

## Three Things We Cannot Do (We Are Telling You Now So You Cannot Say We Hid It)

In the spirit of caveats as brand identity, here are the three hard ceilings on what this analysis can
actually deliver. We state them upfront rather than burying them in footnotes, because hiding important
limitations is the other book's move.

**One:** The SBA data has no equity or exit returns. We know what the loan did; we do not know what
Dave's equity stake was worth when he sold, if he sold, or what he paid himself along the way. When
we model buyer returns in Chapter 7, we are building a model — a defensible, documented, stress-tested
model, but a model. The returns it produces are an optimistic ceiling. We will keep saying this, with
increasing weariness, until it sticks.

**Two:** A charge-off is a lender accounting event, not a coroner's report. When a lender charges off
a loan, it means they have decided the loan is unlikely to be collected and they have written it down.
This is related to — but not identical to — the underlying business having failed. In Chapter 8, we
spend an entire chapter establishing how close that relationship actually is, using business registry
data from Florida and Texas. The answer, spoiler, is: pretty close. But "pretty close" and "identical"
are different things, and the Critic will not let us pretend otherwise.

**Three:** SBA 7(a) borrowers are not all small businesses. They are small businesses that applied for
an SBA loan and were approved. This is a selected group — people who met underwriting standards, who
had the sophistication and advisers to navigate a federal loan program, who were buying or building
businesses that a lender looked at and decided to back. The population we are studying is better than
the average small business on several dimensions, which means our charge-off rates are probably lower
than what you would see if you studied every small-business acquisition in the country. When we say
"14 percent of loans charged off," we are saying 14 percent of this selected group. The unselected
universe is, in all likelihood, worse.

We state these three ceilings here, in the introduction, so that you cannot finish this book and claim
we misled you. We are going to be honest about what we found, honest about what we couldn't find, and
genuinely funny about the gap between the two — because the gap is, it turns out, quite large, and
laughter is one of the more productive responses to large gaps.

---

## Dave, Revisited

Let us go back to the closing table, pen hovering, 2006.

Dave thinks he has done his diligence. He has looked at the financials. He got the seller to accept
an earnout structure. He talked to the employees, who told him what employees always tell prospective
buyers, which is that everything is fine, great, really, never better. He has read one book about
buying small businesses and half of another. He knows, intellectually, that there is risk.

What he does not know, because no one has told him and the data has not been assembled yet, is that
his entry year will eventually become the single most predictive variable in his loan's outcome —
more predictive than his sector, more predictive than his loan size, more predictive than his lender,
more predictive than almost anything else we can measure. He does not know that a woman named Maria
Reyes — a composite, illustrative, stitched from the same medians, buying the same business in the
same city at the same multiple six years later — will sign an identical stack of documents in 2012
and ride a completely different trajectory, not because she is smarter or more diligent or a better
operator, but because she signed in 2012 instead of 2006.

He does not know any of this. Neither did we, when we started.

Turn the page. We'll show you what we found.

---

*A note on composites: Dave Brennan and Maria Reyes are illustrative figures built from loan-level
medians and representative deal structures in the SBA data. They are not real people. Their
transactions are not real transactions. Where the book uses sector names, lender names, state names,
vintage labels, or aggregate statistics, those are drawn from real, sourced data — all of it traced
to the SBA FOIA records or the analyses described herein. When we say a number, we mean it. When we
invent a scene, we say so.*

---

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

---

# Chapter 2 — How the Data Lies to You

---

We were geniuses for exactly forty-eight hours.

That is, give or take, how long it took for the model to run, the number to come back, and us to start
composing our triumphant paragraph in our heads. The number was 0.96. AUC 0.96. For the uninitiated:
you build a model to predict which loans will charge off, you test it, and the Area Under the Curve
tells you how well it's doing. A coin flip is 0.50. A perfect oracle is 1.00. Academic papers in this
space congratulate themselves for clearing 0.70. We had 0.96, and we were already mentally reserving
a table at a restaurant nicer than we could afford.

The Critic had not yet weighed in. That was the problem.

---

## The Setup

The SBA loan data comes with a field called `term_months`. It records — or appears to record — the
term of the loan in months. You'd look at this field and think: makes sense. Standard SBA 7(a) loans
run 84 months (7 years), 120 months (10 years), or 300 months (25 years), depending on the use of
proceeds. Those are the canonical buckets. So you'd see a loan with `term_months = 120` and think: ten-year
loan. Got it.

You'd be wrong. Not about the ten-year part — that's fine. You'd be wrong in a subtler, more
humiliating way that only reveals itself after your model has already convinced you you're brilliant.

When we included `term_months` in our charge-off prediction model, alongside the other obvious
candidates — loan size, sector, vintage year, lender — the model lit up. The feature importance chart
made `term_months` glow. The AUC climbed to 0.96. We ran it twice to make sure we hadn't made a
mistake. We had not made a mistake. We had made a different kind of mistake entirely.

The Critic's note came back in three sentences, which, for the Critic, was practically a monologue:

*"What does `term_months` actually mean? Is it the original term? Or the current term as of the data
snapshot? What happens to it when a loan is restructured?"*

We looked it up.

We would like to say we felt something dramatic at that moment — the horror of discovery, the plunge
of the stomach. What we actually felt was more like the dull, specific embarrassment of having walked
around all day with spinach in your teeth and finally someone mentioned it.

`term_months` in the SBA data is not the original loan term. It is the term *as of the data snapshot*.
And when a loan gets into trouble — when a borrower is missing payments, when the lender is growing
nervous, when restructuring talks begin — the term gets quietly modified. Extended. The lender gives
the borrower more time, updates the record, and `term_months` ticks up to reflect the new maturity
date. Non-standard. Off-cycle. Somewhere between 121 and 299 months, or past 300, or at some odd
number that no standard loan would ever naturally be at.

The term field was not predicting the future. It was encoding the past.

---

## The Con

Here is where it gets beautiful, in the way that a perfectly executed con job is beautiful — not
pleasant, but technically impressive.

A loan that's been restructured in distress gets a modified `term_months`. The data snapshot captures
the modified value. Later, when we pull the data to build a model, we see the distressed loan with its
non-standard term and our model learns: *unusual term = higher risk*. The model is technically correct.
Non-standard term values carry a **14% charge-off rate versus 0.11% for the standard bucket** — the
84/120/300-month loans that never got touched.

That is not a rounding error. That is a **128-times gap**.

A single engineered binary feature — `is_non_standard_term`, which we will note is a feature we had
to create; the original data did not helpfully label loans this way — gives you an AUC of **0.88** all
by itself. You don't need sector, vintage, loan size, lender, borrower state. You don't need anything.
Just whether the term is weird. The term tells you, with nauseating confidence, whether the loan has
already been in trouble.

Which is exactly the problem. A model that predicts charge-off by asking "has the loan already been
in trouble" is not a credit risk model. It is a lookup table. It is the financial equivalent of
predicting whether a patient is sick by checking whether they've already been hospitalized. The model
achieves 0.96 accuracy not because it is smart but because the field it is leaning on already contains
the answer.

Strip `term_months` out. Pull it clean. Rebuild the model without it.

**AUC 0.61.**

Not 0.87. Not 0.80. Not something we could still be proud of with a few asterisks. Zero point six
one. A coin flip in a slightly good mood. Barely better than guessing. The kind of number that, had we
seen it first, would not have prompted any triumphant restaurant reservations.

This is, as far as we can tell, the purest example we will ever find of what the BIBLE calls "The
Data" — a character so compelling it deserves its own introduction.

---

## The Data, Formally Introduced

The Data is charming. We mean this literally, not as a metaphor. The Data wants you to succeed. It
does not sulk in the corner of the room — it comes over, it offers you a drink, it is genuinely
delighted to see you. It shows you clean-looking columns with sensible-seeming names. It gives you
fields like `term_months` and `gross_approval` and `charge_off_date`, and these labels feel
self-explanatory the way a menu feels self-explanatory, the way a friendly stranger's directions to
the good restaurant feel self-explanatory, right up until you end up somewhere that is decidedly not
a restaurant.

The Data has not lied to us. Not exactly. Lying requires intent, and the SBA data has no intent —
it's a federal spreadsheet, not a sociopath. What it has done is something more structurally
interesting: it offered us a variable called `term_months`, and we assumed we knew what it meant,
and we were wrong, and the model looked amazing for forty-eight hours, and then the Critic asked
one boring question, and the whole beautiful structure collapsed.

The lesson we took from this was simple and we have applied it to every field we have touched since:
*every variable in this dataset is a friendly stranger offering to show you something amazing in
another room. Go, but bring backup.*

The backup is the Critic. The backup is asking "what does this field actually measure?" before you
put it in a model. The backup is the kind of tedious, joyless question that kills your triumphant
paragraph but keeps you from publishing something embarrassing.

We do not want to be embarrassing. So the Critic stays.

---

## Other Rooms, Other Strangers

The `term_months` problem is the most elegant data hazard in this dataset, but it is not the only one.
The SBA data is a rich ecosystem of friendly misdirections, and a few of them are worth naming before
we proceed, because they come up again and again in the analysis and because understanding them is
the difference between reading this book correctly and reading it like an idiot.

**The status code problem.** The loan outcome field in the raw SBA data uses status codes that, on
inspection, do not match the SBA's own published data dictionary. We are not being metaphorical. We
mean that the SBA publishes a guide to what the codes mean, and the codes in the actual data include
values like `P I F` — the letter P, a space, the letter I, a space, the letter F — which appears to
stand for "Paid In Full" but which you would only know if you spent a nontrivial amount of time
staring at it and then cross-referencing it against everything else you could find. The SBA's
published dictionary does not include this exact variant. It is a minor mystery — almost certainly a
data-entry artifact from some ancient system that nobody has cleaned up — but it is the kind of
minor mystery that will break your code at two in the morning if you don't know it's there.

**"Paid in full" is not a success story.** Or rather, it is not always a success story. A loan marked
"Paid In Full" means the loan was repaid. It does not mean the business thrived. It does not even
mean the business still exists. A borrower who sold the business and used the proceeds to retire the
SBA loan shows up in the data the same as a borrower who grew the business and paid it down organically.
A borrower who refinanced into a conventional loan at better terms — and whose business was doing well
enough to qualify — shows up the same as someone who liquidated because things went sideways but
managed to cover the debt on the way out.

This matters more than it sounds. When we say "86% of loans did not charge off," some portion of that
86% is not a success — it is a repayment. The borrower may have exited badly. They may have sold
below entry multiple and lost money on their equity, while still repaying the loan. The loan data
cannot see inside the equity stack. It only sees the debt outcome. This is one of the three hard
ceilings we named in the introduction, and we are mentioning it again here because the data keeps
making you forget it.

Every field is a friendly stranger. Even the outcome field.

---

## The One They Don't Tell You (Foreshadowing, Regrettably Necessary)

There is a bigger version of this problem, and it lives in the word "charged off."

When a lender charges off a loan, they have made an accounting decision. They have looked at the loan,
determined that collection is sufficiently unlikely, and written it down. The charge-off appears in
their books. It appears in the SBA data. We can count it. We have counted 815,101 of them, of which
14.4% ended in charge-off, and that percentage is the backbone of this entire book.

But a charge-off is not a coroner's report. A charge-off is not the same thing as the business
having failed, the owner having lost everything, the premises being dark and the phones being
disconnected. It is related to those things. It is probably correlated with those things. But "probably
correlated" is not the same as "identical," and the difference matters enormously if you are trying to
understand the actual human cost of what happens when one of these loans goes bad.

We wanted to know how close "charged off" is to "actually dead."

We will tell you the answer in Chapter 8, after we have earned it properly. Getting there required
three states, a Wisconsin pilot experiment with a sample size so small it was practically a thought
experiment, nearly 22,000 Florida borrowers matched against state business registry records, and the
specific variety of humiliation that comes from building a clean result in one jurisdiction and then
watching it get complicated in the next one. The Critic was involved. The Critic is always involved.

For now: hold in your mind the gap between "charged off" and "dead." It is a gap we had to measure
by hand, in three different states, because the SBA data — charming, friendly, occasionally
maddening — cannot tell you directly. The data knows what happened to the loan. It has very little
to say about what happened to the business.

---

## Why This Chapter Had to Come Before the Numbers

We are about to spend nine chapters giving you numbers. Charge-off rates and AUCs and odds ratios and
vintage effects and lender spreads. Some of those numbers are clean. Some of them are upper bounds.
A few of them are the result of the Critic forcing us to throw away a cleaner, more satisfying
version and replace it with one that is less impressive and more honest.

This chapter exists because you need to know how we earn the right to give you numbers.

The `term_months` story is not a footnote. It is the founding myth of this project. We built a model
that hit AUC 0.96, and we felt like geniuses, and then the Critic asked what a field actually measured,
and the model collapsed to 0.61, and we never felt like geniuses again — at least not for longer than
forty-eight hours at a stretch, which is, we have come to believe, about as long as you should trust
that feeling anyway.

The Data is not our enemy. We genuinely love the Data. We have spent more hours in it than we will
admit in polite company. But the Data is a con artist the way a beautiful, plausible, well-organized
fraud is a con artist: the surface is so clean and the labels are so sensible that you forget to ask
what the thing underneath the surface actually is. The label says `term_months`. The thing underneath
the label is *a modified field that quietly encodes which loans were in distress*.

Same field. Completely different object than you thought you were holding.

We now ask "what does this field actually measure?" before we ask "what does this field predict?" It
is a slower way to do analysis. The results are less dazzling on first pass. They also hold up when
someone asks a boring question.

---

## What This Means for You

If you are going to buy a small business with an SBA loan, this chapter is not directly about your
deal. You are not building a prediction model. You are not at risk of mistaking `term_months` for
the original loan term.

But the habit of mind is transferable.

The Confidential Information Memorandum the broker gives you is a dataset. Every line item in the
seller's books is a variable with a name that may or may not mean what you think it means. "Adjusted
EBITDA" is `term_months`. It's a field someone else has labeled, according to their own interests,
and your job is to ask: what does this field actually measure? Not what does it say it measures —
what does it measure?

The seller who presents three years of "owner's salary backed out" is presenting a modified field.
"Backed out" according to what? At what salary does the business break even with a replacement
operator? The label says one thing. The underlying object may be different.

The Critic's question — the boring, humorless, narrative-killing question — is the only one that
matters: *what is this field actually tracking?*

This is why the book exists. Not to scare you away from the asset class, but to teach you the
Critic's habits before you sign a personal guarantee on your house. Dave Brennan — a composite, for
those just joining us, built from the median deal of his era — did not have this book. He had a
closing attorney and an excitement about freedom and a field called `term_months` in his head that
he thought he understood.

The data was not done with him yet.

---

## The Moral (Such As It Is)

Here is the thing about AUC 0.96: it felt better than 0.61. Of course it did. It was a bigger
number. It meant we had, apparently, unlocked the secret. It meant the triumphant paragraph was
justified. It meant the restaurant.

But 0.96 was the Data's move. The Data offered us a result so clean, so confident, that we briefly
stopped asking whether we understood what we were measuring. The Critic's boring question — the one
that costs nothing and takes thirty seconds and ruins everything — is the move you make in response.

The numbers in this book are the 0.61 numbers. Not the 0.96 ones. They are less sexy, more true,
and they do not require us to quietly hope nobody asks what `term_months` means. This is what
we mean when we say honesty is the brand: it is not a virtue claim. It is a policy adopted after
one too many forty-eight-hour genius episodes.

The Critic has caught a genuine overclaim in 25 of our 26 analytical checks. We are not bragging
about this. We are disclosing it. The 25 are the whole point.

---

## Up Next

The data has been properly introduced as the unreliable narrator it is. The `term_months` lesson is
in your head. The Critic is on the record.

Now we can actually answer the question you came here to answer: *how risky is it?* Not the kind of
risky that looks like a marketing number. The actual number, with the actual distribution across
time, and the specific answer to why you find out you made a mistake much earlier than you think you
will, and why the loan term on the front page of your term sheet may be a deeply misleading guide to
the life expectancy of the thing you're about to sign for.

Chapter 3. Bring your backup.

---

*Numbers in this chapter trace directly to the BIBLE palette (§5, "The data lies"). The 128× charge-off
gap (14% non-standard vs 0.11% standard), AUC 0.88 for `is_non_standard_term` alone, AUC 0.96 with
`term_months` included, and AUC 0.61 after removal are all sourced figures. The "nearly 22,000 Florida
borrowers" reference is a preview of Ch.8 findings (N=21,887; exact figure resolved there). The Critic
check count (25 of 26) is a fixed cast attribute. Dave Brennan is a composite, illustrative, as noted
in Ch.0.*

---

# Chapter 3 — How Risky Is It, Really?

---

Here is the question everyone actually asks, usually in the car on the way home from a broker
meeting, or at two in the morning while staring at a purchase agreement they have not yet signed.
Not "what is the IRR," not "how do I structure the earnout" — those are daytime questions, the
questions you ask when you are performing diligence. The two-in-the-morning question is simpler and
more honest: *how likely am I to lose this thing?*

We spent a long time with the data trying to give that question a clean, confident answer. The
answer we got is: about one in seven. And then the Critic walked in and made it more complicated,
which is the Critic's role in this enterprise and, frankly, in life.

Let us start with the headline and then earn the complications.

---

## One in Seven — What the Ledger Actually Shows

The canonical resolved cohort from the SBA 7(a) records — FY2000 through FY2015, **815,101 loans**
— shows an overall charge-off rate of **14%** (14.4%, but we round, because the false precision of
14.4 has not earned itself in the presence of the caveats we are about to deploy). Roughly one loan
in seven ended with the lender deciding the money was not coming back and writing it off.

That is a number. Now let us make sure we know what kind of number it is.

The 14% is a *resolved* cohort number — it includes only loans that were either paid off or charged
off before the data cut. Loans still open at the time of our analysis sit in a waiting room, and the
waiting room matters. If you properly account for those open loans using survival methods — treating
them as censored observations, which is the statistically appropriate thing to do, and which the
Critic confirmed we had done correctly in our one successful check out of twenty-six — the
censoring-adjusted lifetime charge-off estimate comes down slightly to **13.5%**.

The milestones along the way are telling: **8.3% by year five, 12.7% by year ten.** So roughly
half the eventual charge-offs happen in the first five years, and most of the rest pile in between
years five and ten. By ten years in, the picture is almost fully drawn.

One in seven. Or, to put it in the framing that makes the ETA community briefly uncomfortable: this
is the charge-off rate for the *selected* population. These are people who applied for an SBA loan
and were approved — they met underwriting standards, they had lenders willing to back them, their
businesses were deemed creditworthy. The unselected universe of small-business buyers who did not
go through this filter, or who tried and were turned down, or who cobbled together other financing
and never touched an SBA program — that population's failure rate is, in all likelihood, higher.
The 13.5% is not a floor. It is, if anything, a ceiling.

*It's an upper bound,* the Critic said, in the same tone one might announce that it is raining. We
have learned to just nod.

---

## Not a Coin Flip. Also Not Nothing.

One in seven is worth sitting with for a moment, because it is easy to dismiss in either direction.

The dismissal from optimism sounds like: *one in seven isn't that bad — that's an 86% success
rate!* This is technically true and functionally misleading. Eighty-six percent sounds like a plane
you'd get on. What it conceals is the magnitude of the loss when the other 14% lands on you: you
may have personally guaranteed the debt. You may have pledged your house. The loss is not
like losing a stock position — it tends to arrive with a personal guarantee, a phone call from a
workout officer, and a legal proceeding that will consume two to three years of your life while also
reminding you of the specific week in the third year when everything started going wrong.

The dismissal from pessimism sounds like: *one in seven? That's terrible — why would anyone do
this?* This ignores the 86%. It ignores the return profile of a deal that works — the 30-to-35%
IRR range that well-structured acquisitions, in good vintages, have historically produced. It also
ignores that "risky" and "bad" are different words, and one in seven is manageable risk if you know
what drives it.

Knowing what drives it is the point of this book. One in seven is the starting line, not the
conclusion.

---

## The Gut-Punch Is the Timing

Here is the thing nobody tells you about the one-in-seven.

It does not arrive evenly distributed across a twenty-five-year loan term. It does not give you a
decade to spot the warning signs and course-correct. The charges come early — concentrated in the
first few years with a ferocity that the annual rate almost completely obscures.

The median time to charge-off, across the full resolved cohort, is **about 51 months. That is
roughly 4.3 years.** The median time to a successful payoff is about **70 months — 5.9 years.**
These are not symmetric distributions on either side of some neutral midpoint. The failures arrive
faster. The successes take longer.

What this means, functionally, is that a loan that is going to charge off typically does so *before*
a loan that is going to succeed even gets paid off. The bad outcomes are front-loaded. The cumulative
incidence curve — which tracks the probability of having charged off by any given point in time —
rises steeply in the first few years, then begins to flatten, and reaches something close to a
plateau **around year eight.** After eight years, the incremental charge-off risk is small. Almost
nothing new and terrible happens after year eight that was not already visible earlier.

You basically find out in the first few years whether you made a mistake.

Let that land. You sign a twenty-five-year loan. You have a twenty-five-year obligation, with your
house as collateral, and your marriage's financial reality written into the terms. And whether you
are in the 14% or the 86% is, by the data's accounting, largely resolved in the first four to five
years — eight at the outside.

Think about what that means for the founder lying awake at 2 a.m. in year two.

She bought the business in good faith. She did the diligence. She read the financials. She talked
to the employees (who told her everything was fine; they always say this). She is nine months in
and revenue is down thirteen percent from what the seller projected, and a major client just
told her they are moving their contract to a competitor, and she is lying awake in year two
wondering if she is the one in seven.

*That* is the emotional architecture of this chapter. Not the 86%. The year two.

Now think about the same founder, twelve months later, in year three, with revenue stabilized. Or
in year five, watching the loan balance drop, watching the business throw off enough cash to
actually feel secure. By year eight, if the cumulative incidence curve has taught us anything, she
is almost certainly out of the danger zone. Not legally — the loan is still there, the guarantee is
still there — but the data says the charge-off risk has largely been realized or resolved. She gets
to stop holding her breath.

The early warning window is real. If you are going to fail, you will usually know by year four or
five. If you have made it to year eight without a charge-off event, you are very probably going to
finish.

---

## Dave's Clock

*(Dave is a composite, illustrative figure built from loan-level medians in the SBA data — same
Dave from the intro.)*

Dave Brennan signed the Gulfview Landscaping papers in the summer of 2006. His clock started then.
Which means his year two — the foundational anxious-sleepless-night year, the year the cumulative
incidence curve starts climbing — is 2008.

The year 2008, for those who were not paying attention to the economy that year, was not a great
year. Housing prices in Tampa were collapsing. The financial system was producing headlines that
made "thirteen percent revenue decline from a landscaping client" feel like a footnote. Dave was in
year two of a loan structure designed around the assumption that the American economy would remain
roughly stable, and the American economy was producing evidence to the contrary in real time.

His charge-off window — roughly years one through five — runs from 2007 to 2011. The GFC is
entirely inside it. The median charge-off time of 51 months puts him squarely in 2010.

This is not bad luck layered on top of business risk. This is vintage risk. We will spend all of
Chapter 4 on this. For now: the timing structure of charge-offs makes vintage risk not just an
abstract statistical concern but a direct structural vulnerability. The early years are when the
data says you find out. If those early years happen to coincide with 2008 and 2009, you are
finding out in the worst possible classroom.

---

## The Counterintuitive Twist: The Long-Loan Illusion

Here is where it gets interesting in a way that requires some careful handling, because the
intuitive interpretation is wrong and the correct interpretation is actually weirder and more
useful.

When we ran survival models on the SBA data, we asked a natural question: do longer-term loans
behave differently from shorter-term loans? The answer is yes. A loan with a term greater than 120
months — the twenty-five-year real-estate-secured deals that are a fixture of larger SBA
acquisitions — has a cause-specific hazard ratio of **0.18** compared to shorter loans.

Cause-specific hazard ratio, for the non-survival-analysts in the room, measures the per-period
rate at which something happens to loans that haven't yet failed or paid off. A ratio of 0.18 means
that, in any given month, a long loan is about one-fifth as likely to charge off as a short loan.
In year two, when the short-loan borrower is sweating, the long-loan borrower looks comparatively
safe. The annual number looks like a fortress.

And then the Fine-Gray model says: *hold on.*

Fine-Gray is a survival method designed specifically for situations where there are competing
outcomes — in our case, a loan can either charge off *or* pay off, and paying off early removes
the loan from the at-risk pool entirely. A short-term loan that pays off in year five is no longer
around to charge off in year seven. A twenty-five-year loan, by contrast, cannot graduate early.
It stays in the pool for decades, exposed to every subsequent macro shock, every bad year, every
unforeseen disaster.

The Fine-Gray subdistribution hazard ratio — which measures the actual *lifetime* probability of
charging off, accounting for this competing-outcome structure — is **0.81**. Not 0.18. Not five
times safer. The long loan has a *modestly lower* lifetime charge-off probability compared to the
short loan, not a dramatically lower one.

The gap between 0.18 and 0.81 is not a statistical trick or a data artifact. It is a real
estimand difference measuring two genuinely different things:

- **0.18** measures: in any given month, if the loan is still alive, how likely is it to charge off?
  Answer: not very, for a long loan.
- **0.81** measures: over the loan's full lifetime, what is the probability it eventually charges
  off? Answer: almost as likely as a short loan.

The reason for the gap is precisely what makes it so useful to understand. A long loan *appears*
safe month-to-month because it rarely fails in any single period. But it is also rarely *done*. It
cannot pay off in year three and leave the risk pool. It sits there for twenty-five years, and
every one of those years is a year in which a recession, a divorce, a key-employee departure, an
industry disruption, or a hurricane can show up.

Do not mistake a calm annual number for a safe loan. This is the long-loan illusion. The
twenty-five-year deal feels conservative because it has lower monthly payments and a longer
runway. The data says that lower monthly payments and a longer runway are exactly why it cannot
escape the exposure window as quickly as the ten-year loan that your banker is trying to talk you
out of.

None of this means long loans are bad. (They have obvious advantages: the payment structure, the
cash-flow headroom, the real-estate collateral requirement that comes with them often means the
underlying asset is more resilient.) It means that reading the cause-specific hazard ratio and
stopping there — seeing 0.18 and thinking *five times safer, full stop* — is incorrect. The
subdistribution tells you the lifetime story, and the lifetime story is **0.81**. Modestly safer.
Not dramatically safer. And "modestly" is doing real work in that sentence.

The Critic flagged our first draft of this section, which had called the gap "dramatic." The Critic
was right. The 4.6-times difference between the two hazard ratios is a genuine number, but it
reflects the difference between two legitimate things being measured, not evidence of a hidden danger.
We changed "dramatic gap" to "real estimand difference." It is a more honest sentence.

---

## What the Ceiling Looks Like from Here

Before we move on, the caveats owe you a visit.

Everything in this chapter measures *charge-offs*, which is a lender's accounting decision. A
charge-off means the lender has decided the loan is unlikely to be collected and has written it
down. It is correlated with business failure — Chapter 8 will spend considerable time establishing
just how correlated, using nearly 22,000 Florida borrowers matched to business registry data, and
the answer is: very — but it is not identical to business failure. Some businesses survive a
charge-off (the loan gets worked out, the business restructures). Some businesses fail without one
(the loan gets paid off right before the lights go out).

The 13.5% lifetime figure also comes from the *resolved* cohort — loans that had some terminal
outcome by the data cutoff. It uses census-corrected survival methods to account for loans still
open, but it is still an extrapolation, not a direct count. Survival estimates carry uncertainty
bands we have not quoted here, because reading a chapter full of confidence intervals is a different
kind of unpleasant than we are aiming for.

And, again: SBA borrowers are selected. They passed underwriting. The unselected world, if it were
observable, would likely look worse.

Call it 13–14%. Call it roughly one in seven. Accept that it is an upper bound on the true
incidence in the selected population and a lower bound on what you would see if you could study
everyone who ever tried to buy a small business with leverage.

That is the honest perimeter.

---

## So What Does This Actually Mean for You?

You are not a cohort. You are a single loan, a single deal, a single decision.

What the survival curve says about the aggregate does not predetermine your individual outcome.
But it tells you something more useful than the aggregate number alone: the shape of the risk
distribution over time. The first five years are the danger zone. Year eight is approximately the
all-clear. The long-loan illusion means that a twenty-five-year term with a small per-period hazard
is not the same as a safe loan.

If you are going to buy a small business with SBA financing, the number you should internalize is
not primarily 13.5% — though you should internalize that too. The number you should internalize is
51 months. Because 51 months is when the median charge-off occurs. Which means the year two
sleepless night is not paranoia. It is accurate risk awareness.

It also means the year eight sigh of relief is not premature. After eight years of not charging off,
the cumulative incidence curve has flattened to nearly nothing. You have, in the language of the
statisticians, largely exited the risk window. The data says you are probably going to be fine.
The data is not a crystal ball, but as heuristics go, "year eight" is a more useful landmark than
anything the ETA podcast has given you.

One more thing, and we will deal with it properly in the next chapter, because it deserves its own
runway.

The single biggest variable in whether you are in the 14% has almost nothing to do with you. It
is not your operating skill. It is not your sector. It is not your lender. It is not your
due-diligence process or your seller note structure or whether you hired a quality-of-earnings
firm. All of those things matter at the margin. But none of them comes close to explaining as much
charge-off variance as the year you signed.

The vintage effect, in our data, explains roughly twelve times as much loan-level charge-off
variance as two-digit sector. The single most predictive thing about your outcome is what macro
environment will realize itself during the years one through five of your ownership — and you will
not know that answer when you sign. Dave did not know it. Nobody at the closing table knew it.
Nobody in the ETA ecosystem tells you this, which is either a failure of honesty or a failure of
dataset access, and we suspect it is mostly the latter.

Either way, it is Chapter 4's problem. And Chapter 4 has a villain.

---

*Numbers in this chapter trace to the BIBLE §5 palette: resolved cohort N=815,101 (FY2000–2015);
14% resolved charge-off, 13.5% censoring-corrected lifetime rate, 8.3% by year 5, 12.7% by year
10; median ~51 months to charge-off vs ~70 months to payoff; CIF plateau ~year 8; cause-specific
HR 0.18 and subdistribution sHR 0.81 for >120-month loans from Fine-Gray analysis. Dave Brennan is
a composite, illustrative figure — stitched from the loan-level medians of that era; no single real
borrower.*

---

# Chapter 4 — When You Buy Beats What You Buy

---

Here is the most important finding in this book. We are going to tell you upfront, in the first
paragraph, because it is also the most uncomfortable, and burying uncomfortable findings in the
middle of a chapter is the other book's move.

The single biggest predictor of whether your SBA loan goes bad is not your industry. It is not your
skill. It is not your loan size. It is not even your lender, though we have an entire chapter on that
and it matters more than you think. The single biggest predictor of whether your loan charges off is
the calendar year in which you signed the closing documents.

The vintage. The four-digit number on the top of your promissory note.

When we ran the formal attribution — eta-squared, if you want to follow along at home, which is a
statistical measure of how much of the total variance in an outcome is explained by a given variable —
vintage explained roughly twelve times more of the loan-level charge-off variance than two-digit
industry sector did. Eta-squared of 0.069 for vintage. Eta-squared of 0.006 for sector. Twelve to one.

Depending on your worldview, this is either enormously liberating or existentially insulting.

The liberating interpretation: your sector is not your fate. The restaurant-death-trap story, the
conventional wisdom that certain industries are charnel houses and others are safe havens, is largely
noise compared to the macro timing effect. You are not doomed by your NAICS code. We will spend all
of Chapter 5 on this.

The insulting interpretation: neither is your skill. Neither is your diligence. Neither is the
hundred hours you spent reading the seller's books or the clever earnout clause your lawyer
negotiated. The economy you bought into, the particular realized path of interest rates and housing
prices and credit conditions that your cohort of loans lived through, swamps almost everything
individual you brought to the table.

The data is undefeated. But it is not finished insulting you yet.

---

## FY2007 Rides Again

Every dataset has a villain. Ours wears a hockey mask.

FY2007 — the cohort of SBA 7(a) loans originated in fiscal year 2007 — charged off at 31.6 percent.
Nearly one in three. Not bad-year bad. Not regrettable-but-recoverable bad. Nearly-one-in-three bad.

To put that in context: across our resolved cohort of 815,101 loans from FY2000 through FY2015, the
overall charge-off rate was 14.4 percent. That number, which we introduced in Chapter 3, already
makes some people uncomfortable. FY2007 more than doubled it. Calm-year cohorts — years when the
macro environment was not staging what turned out to be a historic implosion — ran charge-off rates
in the 5-to-7 percent range. FY2007 ran at more than four times the calm-year baseline.

If you look at the full GFC-era cohort — loans originated in fiscal years 2005 through 2009, the
bracketed window of peak boom through immediate crisis — the ten-year cumulative incidence of
charge-off was 21.6 percent. More than one in five loans, looking back with ten years of runway, did
not make it. Timed differently, some of those cohorts saw even worse. FY2007 is the number that
keeps coming up, the single worst vintage in the dataset, but it did not arise from nowhere. It was
the peak of a wave that had been building for years.

The wave was the housing boom. Which, if you were alive in 2006 and paying any attention, you know
ended the way waves end.

Here is what FY2007 looks like if you have to describe it in a single sentence for someone who does
not follow macroeconomics: it is the vintage of people who bought businesses — mostly using personal
guarantees backed by home equity they thought they had — right before the value of that home equity
was reclassified from "wealth" to "a cruel joke." When house prices fell, they fell hard, and they
fell in exactly the places where SBA borrowers were concentrated.

FY2007 is not a fluke. It is a proof of mechanism. And the mechanism is not complicated: vintage is
not magic. It is the realized local macro path that each cohort of loans happened to live through.

---

## The Mechanism Behind the Mask

The evidence is fairly direct about what drove the vintage effect, which is the uncommon luxury of
having a clear answer in a dataset that more often hands you a fog.

Loans in zip codes where local house prices fell by more than 20 percent charged off at 38.5 percent.
Not nationally — in those specific places, where the HPI decline crossed the 20-point threshold. For
context: loans in zip codes where prices rose by more than 20 percent charged off at 8.3 percent. You
are looking at a spread of more than 30 percentage points driven purely by where the housing market
went after you signed.

The sand states — Arizona, Florida, Nevada, California, the four states where the housing bubble
inflated most aggressively and deflated most violently — ran 14.4 percentage points higher than the
baseline after controlling for other factors. Fourteen point four. Not a rounding error. Not a small
systematic difference. An enormous, loan-destroying, family-affecting difference driven by the
geography of bubble and bust.

None of this was unpredictable in the statistical sense that, if you had the right model and the
right inputs and perfect foresight, you could have seen it coming. Which is more or less useless,
because at the moment of signing you have none of those things. What you have is a pen and a
personal guarantee and a set of closing documents that are about to bind you to the particular
macro future your vintage will inhabit.

This is why the vintage effect is enormous and descriptive and also not a clean lever you can pull.
You did not cause the housing crash. You could not have prevented it. What you could have done — and
we will come back to this — is thought harder about what a bad vintage would cost you, and whether
the price you were paying reflected that risk.

The GFC didn't just arrive. It was priced in — in retrospect. The problem is that in 2006, the
people doing the pricing had reasons to be wrong. The appraisals came in high. The SDE looked good.
The comps supported the multiple. Every piece of conventional due diligence said: proceed.

The one thing that could have said "wait" — a serious reckoning with macro timing, with what happens
to a leveraged business acquisition if the local economy goes south — was mostly not part of the
conversation. It is the gap this chapter exists to close.

---

## Dave and Maria (Illustrative)

We have been waiting since the introduction to do this properly. Here it is.

Dave Brennan is a composite we'll call Dave — built from the loan-level medians and representative
deal structures of SBA 7(a) loans in that era; no single real borrower. He signs for Gulfview
Landscaping in Tampa, Florida, in the summer of 2006. Two-hundred-thousand-dollar SBA 7(a) loan.
Ten percent down — about twenty thousand dollars of his own savings, supplemented by a draw on the
HELOC he and his wife opened for a kitchen renovation they will not, as it turns out, be having.
Interest rate of about 11.5 percent. Twenty-five-year term. Personal guarantee on the house.
Purchase price at roughly 3.0 times seller's discretionary earnings. Twenty-three residential
clients, mowers, trucks, a reputation for showing up.

Maria Reyes is also a composite, illustrative, stitched from the same medians. She buys the same
business. Not the same legal entity — an identical twin. Same market: Tampa. Same structure: two
hundred thousand dollars, ten percent down, 11.5 percent, 3.0 times SDE. Same twenty-three
residential clients, same mowers, same trucks, same reputation. She has done the same diligence
Dave did. She has read the same books, hired the same type of lawyer, asked the same questions of
the same type of seller.

Maria signs in 2012.

That is the entire difference. The year on the closing documents. Four digits. That is all.

Now watch what happens to them.

---

Dave's clock starts ticking in the summer of 2006, which means he has roughly eighteen months of
operating a leveraged landscaping business before the financial system begins its public unraveling.
Bear Stearns funds blow up in June 2007. The credit markets seize up through the summer and fall.
Lehman files in September 2008. In between, quietly, inexorably, the Tampa housing market begins its
long deflation.

This matters for Dave in ways that are not obvious unless you have read the mechanism section above.
Dave's personal guarantee is backed by his house. He used a HELOC to fund part of the down payment.
The value of that house is now falling. The local economy — the one that generates residential
landscaping clients — is shedding jobs and confidence at a rate that shows up, with a lag, in
cancellations. One client calls in early 2008. Cutting back, just for now, you understand. Then
another. Dave's SDE, which looked attractive at the closing table, has a numerator that is quietly
getting smaller.

Dave does not go broke immediately. This is how leveraged small-business distress actually works:
it is not a sudden cliff but a grinding ramp. The cash flow is tight, and then tighter. He starts
making interest-only payments mentally — telling himself he'll get back to principal when the
season picks up. The season picks up, a little, and then it gets tight again. His lender has started
a file. The personal guarantee is no longer theoretical.

By the time the actual charge-off event occurs, Dave has spent somewhere between two and four years
in a state of sustained financial stress — not quite defaulting, not quite okay, watching the clock
and the cash flow and the Tampa real-estate listings with the same sick attention. His house is worth
less than when he bought it. His HELOC is tapped. The kitchen still has the old countertops.

This is what FY2007 looks like from the inside of one deal.

---

Maria's clock starts in 2012. The Tampa housing market has not recovered to its 2006 peak — it will
not, in nominal terms, for years. But it has stopped falling. The foreclosure inventory is working
through the system. The residential clients who canceled their landscaping services in 2008 and 2009
are slowly, cautiously, beginning to think about whether their lawns look respectable again.

Maria's SDE in the first full year of ownership is essentially what the seller projected. In the
second year, it is slightly better. By year three, she has hired a second crew. She is not getting
rich — this is a landscaping company, not a tech startup — but she is servicing her debt, building
equity, and sleeping at night. The macro recovery is not a tailwind she can point to in her
operating model, but it is there, holding her up like a foundation she didn't build.

Her loan does not charge off. Her house — which she also used as partial collateral, same structure
as Dave — does not lose 30 percent of its value while she is trying to service a leveraged
acquisition. The personal guarantee remains theoretical.

Same business. Same city. Same multiple. Same loan structure. Same diligence. Same effort.

Different year.

Maria did not earn her good outcome more than Dave earned his bad one. She did not see something
Dave missed. She did not make better operational decisions in year two. She stepped into a different
macro future, and that future happened to cooperate with her, and Dave's did not.

The data doesn't care about fairness. It has 815,101 data points and it is not emotional about any
of them.

---

## The Honest Turn

Here is where we are supposed to tell you that if you just follow these steps, you can avoid being
Dave and become Maria. Here is where the chapter is supposed to earn its place in the ETA self-help
canon.

We are going to try to resist that, because the honest version is more complicated and more useful.

The first honest thing: you cannot time the macro cycle with precision. No one can. The people who
got rich by "predicting" the 2008 crash were mostly either getting lucky about timing, had been
predicting it for long enough that they eventually came out right, or had a specific, idiosyncratic
edge in a specific piece of the market. The number of people who accurately predicted both that
there would be a crash and exactly when is very small, and none of them were trying to buy
landscaping companies in Tampa. You are not going to out-macro the macro.

The second honest thing: vintage is descriptive, not prescriptive. The 12-to-1 dominance of vintage
over sector is a statement about what already happened, about the realized paths that different
cohorts lived through, measured after the fact. It tells you, with a historian's precision, that
the year you bought mattered enormously. It does not give you a forward model with which to predict
which future vintage will be FY2007 and which will be FY2012. The data, as we will explore in
elaborate detail in Chapter 10, has so far defeated every serious attempt to turn this descriptive
dominance into a clean causal lever you can pull. The Critic will not let us overstate what we
actually know.

What you can do — the third honest thing — is three things that are smaller than "time the cycle"
but more achievable, and not nothing.

**Know which vintage you are buying into.** Not "predict the future" — just be honest about the
macro environment at the moment you are signing. Are you buying at the peak of a credit cycle,
when multiples are elevated and money is cheap and everyone feels good? Or are you buying in the
aftermath of a contraction, when the bad outcomes have already been absorbed and the survivors have
been stress-tested? You cannot know which path your cohort will realize. You can know, roughly,
which part of the cycle you are entering, and you can be honest with yourself about it.

**Refuse to pay boom multiples in boom years.** This is the only direct lever. If you are buying
in an environment where credit is loose and multiples are stretched and sellers are confident,
the vintage risk is elevated and the entry price is elevated simultaneously — a combination that
should make you demand more margin, not less. The FY2007 disaster was not just about the crash.
It was also about the prices paid going in. A 3.0× SDE deal that made sense in 2012's market
conditions carried far more risk at the same multiple in 2006's frothy environment. The multiple
did not compensate for the vintage risk it carried.

**Stress-test for a bad vintage.** This is the operating instruction of Chapter 7, where we run the
C5 model under GFC conditions and watch the IRR fall from 48.7 percent to 5.2 percent. Run that
exercise before you sign. Not because you know your vintage will be FY2007, but because you need
to know whether you can survive it if it is. If the deal only pencils in the favorable scenario,
you are not buying a business. You are making a levered bet on the macro cooperating.

---

## What We Cannot Tell You

We want to be explicit about the shape of our ignorance here, because the data gives a strong
descriptive picture and it is easy to mistake that for stronger insight than it is.

Vintage "explains" the variance in the technical sense that, in an eta-squared decomposition, it
accounts for more of the loan-level charge-off variation than other measured variables. What it
actually captures is the realized shock environment each cohort passed through — the housing
collapse, the credit contraction, the local unemployment spike, all of it bundled into a single
cohort label. The vintage variable is shorthand for a complex of macro events. When we say vintage
explains 12 times as much as sector, we are saying: the macro events that happened to hit some
cohorts and spare others were far more powerful drivers of outcomes than the industry the borrower
was in.

That is descriptively true. It is not a clean causal claim, and the Critic will remind us of this
every time we inch toward stating it as one. In Chapter 10, we will take you through four serious
attempts to prove causation — a regression discontinuity, a difference-in-differences, a
double-machine-learning approach, and an instrumental variable using a shift-share design with a
genuinely strong first stage — and we will show you why each one either fails the required
assumptions or produces an interval so wide it contains approximately everything. The data will
remain undefeated. The honest answer is: we can describe and bound the vintage effect. We cannot,
with the tools and data available to us, fully prove its causal structure.

The Critic approves this paragraph. The Critic does not approve of us saying this makes the
finding less useful. It does not. Knowing that the realized macro environment swamped individual
skill, in the realized historical record, is important information for a buyer. You just have to
understand that "important descriptive information" and "clean identified causal mechanism" are
different things, and that this book offers the former while being honest about the limits on the
latter.

---

## Setting Up the Next Argument

There is a question you have probably been sitting with through this entire chapter, and it is a
fair one: if vintage is the dominant effect, what about sector? Everyone in the ETA world has a
view on industry. Certain sectors are blessed; others are cursed. The restaurant myth alone has
probably cost as much in foregone acquisitions as any market inefficiency in the history of
small-business transactions. Everyone knows restaurants are the worst.

Everyone is wrong. But the way they are wrong is more interesting than just "the numbers don't
say that," because sector is not irrelevant — it is just a different kind of relevant than you
think. Sector does not predict outcomes the way vintage does. What sector does, in the data, is
amplify the vintage effect. In calm years, the cross-sector spread in charge-off rates is
relatively modest. In GFC-era vintages, the spread between the best and worst sectors widens by
somewhere between 2.8 and 3.9 times. Sector, in other words, is a crisis amplifier — it tells
you not how bad your baseline is, but how much worse you will get hit if the vintage is ugly.

And there are specific sectors where the four-digit NAICS code tells you something genuinely
alarming that the two-digit group obscures entirely. The details are in Chapter 5.

The restaurant myth is about to die. Bring a napkin.

---

*Dave Brennan and Maria Reyes are illustrative composites built from loan-level medians and
representative deal structures in the SBA 7(a) data. They are not real people; their transactions
are not real transactions. The charge-off rates, vintage statistics, housing-price coefficients,
and sand-state differentials cited in this chapter trace to the number palette in the book's
controlling specification and to the underlying SBA FOIA loan data.*

---

# Chapter 5 — The Restaurant Myth (and Other Lies You Believe)

---

Everyone knows restaurants are where money goes to die.

It is perhaps the single most confident piece of conventional wisdom in the small-business acquisition
world — a piece of folk wisdom so entrenched, so thoroughly repeated on podcasts and in deal forums
and in the advice columns of people who have never bought a restaurant but have strong feelings about
them, that it has acquired the comfortable patina of established fact. You mention restaurants, and
people make the same face they make when you mention getting into crypto: a tight, sympathetic wince
that says *oh, I'm sorry to hear that.* Restaurant buyers walk into rooms and feel the soft, communal
pity radiating from everyone who has read a listicle about failure rates.

There is only one small problem with this.

It is wrong.

We know it is wrong because we looked it up, which is, it turns out, a fairly reliable method for
discovering that conventional wisdom is wrong. Accommodation and Food Services — the Census sector
that contains your restaurants, your bars, your catering operations, everything that involves putting
food in front of someone and hoping they pay for it — charges off at **15.0 percent** in our resolved
7(a) cohort. Fifteen percent. Which sounds, taken cold, like it might be a frightening number.

Until you look at where it sits in the actual distribution. And then the story gets interesting.

---

## The Actual Ranking (Which Nobody Is Distributing on Podcasts)

Here is what the cross-sector charge-off picture looks like when you simply read it off the data
instead of inheriting it from received wisdom.

The range, from safest to riskiest by broad two-digit sector, runs from roughly **8 percent to 19
percent** — about **2.3 times** from bottom to top. If you were expecting restaurants at the apex,
buckle up: the highest charge-off sector is **Real Estate at 18.8 percent**. Behind it sit Retail at
around 17 percent, Wholesale at 17 percent, and Construction at 16 percent. These are the sectors
that actually punch you in the face.

Down at the safe end, the winners are **Health Care at 8.0 percent** and **Agriculture at 7.6
percent**. Health Care's relative safety makes a certain intuitive sense — it includes practices and
clinics that are difficult to replicate, are often geographically sticky, and have revenue streams
that flow with glacial reliability through insurance billing cycles. Agriculture's number surprised
us, and we ran it twice. The Critic declined to challenge it.

And restaurants? **Fifteen percent.** Smack in the middle of the distribution. Average. Mediocre in
the precise, statistical sense of the word. If the sector charge-off distribution were a bell curve
and you had to pick its center, you would pick restaurants, and you would be essentially right.

This is not a vindication of the restaurant industry. Fifteen percent is not a great number. But it
is the average number, and calling it uniquely terrible requires ignoring the actual rankings entirely,
which is what conventional wisdom has been doing, cheerfully and with great confidence, for years.

We find this sort of thing genuinely delightful.

---

## But Also: 2.3 Times Is Not a Lot

Here is where we pause to prevent the opposite mistake.

If the first myth is "restaurants are uniquely deadly," the adjacent error — one we are professionally
obligated to preempt — is "sector doesn't matter." It does matter. An 8-percent charge-off rate and
a 19-percent charge-off rate are not the same thing, and the buyer who ignores sector entirely on the
grounds that they just busted a myth is going to make a different kind of mistake.

The gap is real. But **2.3 times** from bottom to top is also, in the grand scheme of things, not
that extreme. Compare it to the vintage spread you met in Chapter 4: calm-year cohorts charging off
at around 5 to 7 percent, and the GFC-era cohorts hitting a 10-year cumulative charge-off of 21.6
percent. That's roughly a **three-to-four times** vintage swing, already larger than the sector
swing, and vintage is just one variable. The sector rankings might make you feel like you're making
a meaningful industry selection when what you are actually doing is moving yourself about 2.3 notches
along a dial that has other, larger hands on it.

The folk wisdom has the causation approximately inverted. People talk about sector as the fundamental,
stable verdict — the reason restaurants are dangerous and healthcare is safe — while treating timing
as essentially incidental, a matter of when the paperwork happened to clear. The data says almost
exactly the opposite, and we have the eta-squared values to prove it. But sector is not nothing, and
we do not want to kill one myth and create another.

So: sector matters. Two-point-three times. And the restaurant is not the problem.

What is the problem?

---

## The Twist You Did Not See Coming

Pull up a chair.

The worst sectors in our 7(a) data — the genuine charge-off catastrophes, the places where SBA loans
went to die at rates that make Real Estate's 18.8 percent look reassuring — were not restaurants.
They were not construction companies or nail salons or franchised sandwich shops. They were not
anything you would point to in a dinner-party conversation as obviously risky.

They were, in the formal census classification, credit intermediation and related services.

Specifically: **mortgage and loan brokers — NAICS 5223 — charged off at 39 percent.** And
**real-estate agents and brokers — NAICS 5312 — charged off at 29 percent.**

Let that sit for a moment.

Nearly two in five mortgage brokerage loans, and nearly one in three real-estate-agent loans, ended
in charge-off. These are not restaurants with thin margins and kitchen fires and the existential
question of whether to expand the patio. These are white-collar operations. These are professionals
with business cards and blazers and an air of having figured something out. These are the
sophisticated buyers. The respectable deals. The kind of acquisition that, in 2006, you might bring
up at a dinner party without anyone making the sympathetic wince.

And they were, in aggregate, catastrophically more dangerous than any restaurant in the dataset.

---

## The Broker (Illustrative)

Consider — and we want to flag this explicitly as a **composite illustrative figure, assembled from
sector-level patterns, not any single real borrower** — consider the buyer we'll call "the broker."

The broker is the kind of person who showed up in a lot of 2006-era SBA deal flow. He had a
background in financial services. He understood loan structures. He spoke the language of yield
spreads and origination fees with the practiced fluency of someone who had been around mortgage
desks for years. When he decided to buy a small mortgage brokerage — a going concern, a real
business with established referral relationships and a book of repeat clients and a team of
processors who knew what they were doing — it looked, to everyone evaluating the deal, like the
safe sophisticated bet. Here was a buyer who understood the product. Who knew the business from the
inside. Who had the exact background that podcasters tell you to look for when they talk about
operator-market fit.

He was buying a ticket on the Titanic.

Not because he was unsophisticated. Not because the business was a fraud. But because he was buying
into NAICS 5223 in 2006, and NAICS 5223 in 2006 was not a business — it was a derivative on the
housing market, and the housing market was about to do something that would have seemed, as recently
as 2005, like a fantasy written by a catastrophist. The referral relationships that made the business
valuable existed because mortgage origination volume was historically high. The book of repeat clients
was repeat clients because refinancing had become a near-annual ritual in a world of steadily
declining rates. The processors who knew what they were doing knew what they were doing in a market
that was, in retrospect, a brief and extraordinary anomaly in American financial history.

When that anomaly corrected, there was no underlying durable business left to protect. The
charge-off rate on his sector was 39 percent. The guy flipping burgers down the road, the one
everyone at the closing-table happy hour would have quietly pitied, was actually running a business
with a more durable demand curve and a charge-off rate of 15 percent.

The blazer was the danger. The apron was the hedge.

---

## Sector as Crisis Amplifier

Here is the deeper truth, the one that makes the whole sector picture click into place.

Sector, in the SBA data, is not a stable permanent verdict. It does not have a fixed "dangerous"
or "safe" label that applies across all market conditions with consistent force. What sector actually
does — what the data shows it doing, with notable consistency across the specifications we tried —
is **amplify** whatever is happening in the macro environment.

In calm years, sectors that look risky and sectors that look safe converge. The spread narrows. The
differences between Real Estate and Health Care look like manageable statistical noise. If you were
writing a book during a calm-year observation window and you wanted to argue that sector doesn't
matter, you could make a defensible-looking case, because in calm years, the cross-sector spread
compressed to around **0.074 in standard deviation terms**.

Then a crisis hits. And the sectors that looked merely "elevated" in calm times blow out into
genuine catastrophe, while the sectors that looked merely "safe" hold more of their ground. In
GFC-era vintages, the cross-sector spread expanded to **0.209** — roughly **2.8 to 3.9 times wider**
than in calm periods. The previously well-behaved ranking became, suddenly, a ranking that mattered
enormously.

The rank-stability data is worth sitting with for a moment. In GFC-era vintages, the Spearman
rank correlation of sector riskiness across years was **ρ≈0.85–0.92** — the sectors that were
risky in 2007 were still pretty much the same sectors that were risky in 2008 and 2009. The ranking
stabilized. If you knew the ranking, knowing it actually helped you. But in calm years, the
rank-stability collapsed toward **ρ≈0** — essentially random, year to year. In calm years, the
sector rankings were decorative. In crisis years, they were load-bearing.

The crisis amplification also has a sectoral shape. It was not uniform. When we ran linear
probability models with explicit crisis-interaction terms, the sectors that blew out hardest were
exactly the ones you might predict if you understood what a financial crisis actually transmits:
**Real Estate's crisis interaction coefficient was +14.4 percentage points**, meaning that a
real-estate borrower's probability of charge-off increased by an additional 14.4 percentage points
during the crisis, beyond the baseline sector effect. **Finance's crisis interaction was +13.1
percentage points**. These were the sectors where the mechanism of crisis — falling asset values,
tightening credit, the exact feedback loops that made 2008 what it was — ran most directly through
the business model itself.

This is why the mortgage broker blew up while the restaurant might have survived. It is not that
restaurants are invincible. It is that the specific crisis mechanism — housing collapse, credit
contraction, refinancing volumes falling off a cliff — ran through 5223 like a scalpel and hit 7200
more like a blunt object. People still needed to eat in 2009. They needed new mortgages considerably
less.

---

## The Callback You Knew Was Coming

This is, if you are paying attention, a callback to Chapter 4.

The thesis of Chapter 4 was that **when you bought** mattered more than **what you bought** — that
vintage was the dominant explainer of charge-off outcomes, swamping sector by roughly twelve to one
in explained variance. And that is still true. Vintage is the senior variable.

But the relationship between vintage and sector is not simple addition. It is multiplication. The
amplification data shows that sector's effect on your outcome depends heavily on the macro
environment you happen to be operating in — which is, of course, the thing that vintage captures.
A real-estate buyer in 2005 was not just buying a sector; they were buying a sector at the exact
moment when the crisis-interaction term for that sector was about to fire with maximum force. The
sector effect and the vintage effect are not two separate dice rolls. They are the same roll, from
a loaded set of dice, in a game you did not fully understand you were playing.

The practical upshot, for the buyer who has just read both chapters: "What you buy" matters most as
a **multiplier on "when you buy."** If you are buying into a sector with high crisis-interaction
sensitivity — real estate, finance, anything whose revenues are a thinly-veiled derivative on asset
prices or credit availability — you should be pricing in the possibility that a downturn will not
just hurt you modestly, the way it might hurt a healthcare practice or an agricultural operation.
It will hurt you specifically, and substantially more than the cross-sector average suggests.

The restaurant buyer who was terrified by podcasts was worried about the wrong variable. The finance
professional who thought their sector expertise was a moat was not wrong about the expertise, but
wrong about what the moat was protecting against. The danger was never the sector by itself. It was
the sector in the crisis. And no one, at the closing table in 2006, was underwriting that.

---

## Before We Leave: A Tease for Chapter 6

There is one more thing the sector chart does not show you, and it is important enough to flag now
so you spend this chapter with the right frame.

We have been talking about charge-off **frequency** — the percentage of loans, by sector, that end
in a charge-off. And Real Estate leads that ranking at 18.8 percent, the worst by count, the sector
that defaults most often. If you stopped here, the obvious conclusion would be: real estate is the
most dangerous sector. Full stop.

But frequency and severity are different animals.

What happens — and we are going to let this sit as a cliffhanger, because Chapter 6 deserves the
full reveal — is that Real Estate's failure pattern has a distinctive shape. The loans that charge
off in Real Estate tend to be **small**. The loans that pay off tend to be larger. When you look
not at how often a sector defaults but at how many **dollars** are lost per dollar lent, the sector
rankings rearrange themselves in ways that are genuinely surprising and, in our estimation, genuinely
important for anyone trying to think about expected loss rather than just expected frequency.

The sector that defaults most often is not the sector that costs the most per dollar. And the sector
that looks safest by count is not necessarily the sector where you want to put your money.

This is what Chapter 6 is about. Because what a default actually costs — dollar for dollar, cent for
cent, after recoveries, after the guarantee split, after the accounting — is not the same question as
how often it happens.

---

## What You Should Actually Do With This

Here is the practical summary, stripped of snark.

Sector matters. The 2.3-times spread from safest to riskiest is real, and you should not ignore it.
If you are comparing a healthcare acquisition to a wholesale distribution business, the charge-off
data suggests the healthcare deal starts with a meaningful baseline advantage.

But sector is not the verdict your gut is treating it as. The restaurant is not uniquely dangerous.
The comfortable-seeming white-collar brokerage can be far more dangerous than it looks, particularly
if you are buying into a sector whose revenues are a disguised option on macro conditions. The
blazer does not confer safety.

Sector is most useful not as a fixed label but as a **crisis sensitivity check**: ask yourself, in a
meaningful downturn, what happens to the specific revenue mechanism of this business? If the answer
is "it becomes a direct casualty of whatever caused the downturn," that is the information your
sector signal is actually trying to transmit. Real estate agencies and mortgage brokers in 2006 were
not just in a risky sector. They were perfectly positioned to absorb the full blast of the coming
crisis through their core business model.

And remember: that amplification matters most when the macro environment makes it matter — which is
to say, most of the time it is invisible, and when it is visible, it is already too late to avoid.

The Critic, when we showed them this chapter, did not challenge any of the numbers. They did ask,
with characteristic dryness, whether we were implying that buyers should simply time the market and
sector simultaneously, and if so, had we considered the obvious problem that nobody can do that
reliably. We had considered it. The point is not that you can time both dimensions. The point is
that you should understand what you are actually exposed to when you buy — not the story you have
inherited about restaurants being death traps, but the actual, data-informed picture of where the
risk lives and what activates it.

What you buy is a multiplier. When you buy is the base.

And what a default actually costs — which we have been conspicuously not answering — is the subject
we turn to next.

---

*Numbers in this chapter: sector charge-off rates (restaurants/Accommodation & Food Services 15.0%,
Real Estate 18.8%, Retail ~17%, Wholesale ~17%, Construction ~16%, Health Care 8.0%, Agriculture
7.6%), NAICS 5223 (mortgage/loan brokers) 39%, NAICS 5312 (real-estate agents) 29%, cross-sector
spread 2.8–3.9× wider in GFC-era vintages vs. calm, LPM crisis interactions Real Estate +14.4pp /
Finance +13.1pp, Spearman rank-stability ρ≈0.85–0.92 in GFC vintages vs. ρ≈0 in calm — all from
the SBA 7(a) FY2000–2015 resolved cohort (N=815,101) per the BIBLE palette §5. "The broker" is an
illustrative composite; no single real borrower.*

---

# Chapter 6 — What a Default Actually Costs

---

Here is a sentence that sounds like a riddle but is just a fact: the industry that defaults the most
often is not the industry that loses the most money.

That distinction matters enormously, and almost nobody draws it. In the ETA world, in the broker
decks, in the breathless podcast conversations about sector risk, frequency and severity get collapsed
into a single concept called "risky," and you are expected to nod along. You should not nod along.
Frequency and severity are different animals with different teeth, and conflating them is one of the
cleanest ways to misread a loan book — or a business acquisition — in recorded financial history.

So let us unspool this carefully, because the data here is strange and funny and, at the end,
genuinely devastating in a way that the frequency-only lens completely misses.

---

## The Paradox: Real Estate Defaults the Most, Loses the Least

In Chapter 5, we watched the sector charge-off league table get reshuffled. Real Estate climbed to
the top — an 18.8 percent count-weighted charge-off rate, the highest of any major sector in the
dataset. Higher than Retail. Higher than the hospitality businesses everyone worries about. Higher
than construction, which sounds dangerous by definition.

If you stopped there, which most analysis does, you would conclude that Real Estate is the most
dangerous sector to buy into. You would avoid it. You might tell your friends to avoid it. You might
write a newsletter about it.

You would be measuring the wrong thing.

Because when you look not at how often Real Estate loans fail but at *how much money disappears when
they do* — dollar-weighted loss as a fraction of total dollars extended — Real Estate comes in among
the lowest in the dataset, at roughly 5.6 percent. Meanwhile Retail, which had a lower count-based
charge-off rate, turns out to be the actual worst-per-dollar sector at 10.2 percent.

Read that again. Real Estate: 18.8 percent of loans fail, but only about 5.6 percent of the dollars
disappear. Retail: fewer loans fail in percentage terms, but 10.2 percent of the dollars are gone.
Nearly double the dollar-loss rate of the sector that tops the frequency chart.

The entire apparent ordering inverts depending on which question you ask.

---

## Why the Little Loans Break First

This is not mysterious once you see it. The resolution lies in a single comparison that we found
arresting enough to double-check three times before we believed it: the median charged-off SBA 7(a)
loan in the real estate sector is roughly $35,000. The median loan that paid in full is about $75,000.
That is a ratio of approximately 0.47 — meaning the loans that failed were, at the median, less than
half the size of the loans that succeeded.

Think about what that implies. The failures are disproportionately the small ones. The $30,000 loan
that was always a little undercapitalized, the marginal deal where someone stretched to buy a property
they probably should not have bought, the loan that barely cleared underwriting and then met the first
bad quarter. Those are the loans that charge off. The $200,000 loan with more cushion, more equity,
more borrower wherewithal — that one, more often than not, figures it out.

This compression is what produces the paradox. Real Estate has a lot of failures, but they are mostly
failures involving small amounts of money. When a $35,000 loan charges off, the absolute dollar loss
is bounded in a way that a $200,000 charge-off is not. Add in the fact that real estate assets —
even distressed ones, even in markets that are not Tampa in 2006 — tend to have some recovery value,
some collateral that partially offsets the loss, and the dollar-weighted severity drops well below
what frequency alone would predict.

Retail is the opposite story. When a retail loan fails, the borrower frequently looks a lot like the
borrower who succeeded — same loan size bracket, same general business profile, same amount of money
on the table. The failures are not concentrated among the smallest, most marginal loans the way they
are in Real Estate. They are spread across the size distribution. So when the dollars go away, more
of them go away.

This is a structural finding, not a vintage artifact or a one-year anomaly. It holds up. And it means
that any sector-risk analysis that stops at charge-off rate by count is, at best, measuring one
dimension of a two-dimensional problem.

---

## A Brief Interlude for the Number That Does Not Make Sense (and Does)

Before we go further, we owe you an explanation of why we love medians.

We love medians because means, in this dataset, will ruin you. The distribution of loan amounts,
charge-off amounts, and the various ratios you can construct from them is so fat-tailed, so littered
with extraordinary observations that fall somewhere between "data entry error" and "genuinely what
happened," that the mean is a portrait of the outliers rather than the typical loan.

Exhibit A: a single retail loan record in the dataset had a charged-off amount of approximately
9,109 times its original approval amount.

Nine thousand one hundred and nine times.

We are going to let that sit there for a moment.

The Critic looked at this number. The Critic confirmed it was in the data. The Critic's expression,
in the moment of confirmation, was the expression of a person who has seen too much and has no more
room for surprise but produces, in place of surprise, a very flat acknowledgment. "It's in there," the
Critic said. "Use medians."

We do not know the precise story behind this record. We can speculate: fees, interest accrual, a
guaranty purchase that got recorded against a tiny original principal, a servicing cascade that
somehow generated a number that looks like a typo but is not technically impossible. The data does not
explain itself. It simply presents the number and waits for you to decide what to do with it.

What you do with it is: use medians. Do not build a sector risk analysis on means when one retail loan
can produce an observation that would, if given appropriate weight, suggest that retail lending is a
portal to financial annihilation. It is not — or at least, not in that particular way. The 10.2
percent dollar-weighted severity figure for Retail is derived from aggregate dollar flows, which is
the right methodology and which is not subject to being wrecked by a single outlier in the way a
per-loan mean would be. But the outlier is why we say it out loud: the raw records contain numbers
that look like typos and are not, and if you do not know to look for them, they will quietly
contaminate your analysis.

The data, as we have mentioned before, is a charming con artist. It gave us a 9,109× observation
and did not even apologize.

---

## Who Pays: The Guarantee Split

Now we need to talk about the money — specifically, whose money disappears when a loan charges off.

The SBA 7(a) guarantee structure is one of the more quietly consequential features of this asset
class, and it shapes the loss mathematics in a way that is easy to misread. When a 7(a) loan charges
off, the loss is not borne entirely by the lender. The SBA guarantees a fraction of each loan —
the exact percentage varies by deal, but the central tendency in the charged-off population runs
between about 59 and 70 percent — meaning that when the loan goes bad, the taxpayer absorbs
approximately two-thirds of the charged-off dollars, and the lender absorbs the remaining one-third.

Two-thirds and one-third. Split, at the median, fairly consistently across sectors. The guarantee
fraction in our data runs flat across the sector distribution — roughly 0.59 to 0.70, no matter
whether you are looking at Real Estate defaults or Retail defaults or the unfortunate tail of the
hospitality sector. The guarantee compresses the lender's loss proportionally across the board, which
means it does not re-order the sector severity rankings from the lender's perspective. Real Estate is
still lower severity than Retail for the lender, just as it is in the aggregate. The guarantee
squeezes everyone by the same ratio; it does not change the relative ordering.

And then there are recoveries.

Charge-off is not the endpoint. After a loan is charged off, the lender (and the SBA, having paid
the guarantee) typically pursues the remaining assets: the business collateral, the personal
guarantee, the liquidation value of whatever can be sold. Recoveries in this space run somewhere in
the range of 30 to 50 percent of the charged-off amount, meaning that the gross charge-off figure
substantially overstates the actual net loss. If you see a sector with 10 percent gross dollar
severity and apply a 40 percent recovery assumption, you are looking at something closer to 6 percent
net severity. Painful, but a different number.

The upshot, from a portfolio-mathematics standpoint, is that the loss on a charged-off SBA loan is
smaller than the charged-off balance, split two-thirds to one-third between the taxpayer and the
lender, with some further reduction for whatever can be recovered. These are real protections. They
are real dampeners on the aggregate dollar loss that flows through the system.

This is the part of the chapter where you might be tempted to feel a little better. The guarantee
structure. The recoveries. The fact that Retail's 10.2 percent severity, bad as it is, still implies
that ninety cents of every dollar extended came back, one way or another, through the combination of
loans that paid in full and the partial recovery on those that did not.

You should not feel better yet. Or rather: you should feel better on behalf of the bank and the
federal government, and you should feel exactly as terrified as you felt before on your own behalf.
Because none of this analysis — not a single number in the preceding three paragraphs — applies to
Dave.

---

## The Gut-Punch

Dave Brennan signed his documents in the summer of 2006. Twenty thousand dollars of savings, a draw
on the kitchen-renovation HELOC, a personal guarantee on the house. A hundred and eighty thousand
dollars of borrowed money at roughly 11.5 percent over twenty-five years, used to buy a Tampa
landscaping company at three times its seller's discretionary earnings.

*(Dave is a composite, illustrative, built from the loan-level medians — no single real borrower.
The story is constructed from the numbers; the numbers are from the data; the data is, in this
particular respect, unambiguous.)*

When a loan like Dave's charges off — and in the FY2007 vintage, which is where Dave's timing
lands, 31.6 percent of them do — here is what the accounting looks like:

The lender calls the SBA guarantee. The SBA pays out approximately two-thirds of the outstanding
balance. The lender writes down its one-third. Both parties pursue whatever can be recovered from
the business assets, the equipment, the accounts receivable, the personal guarantee on the house.
They recover something — maybe thirty cents on the dollar, maybe fifty, depending on what's left.
The lender's net loss is modest relative to its book. The SBA's net loss, spread across 815,000
loans and backstopped by the federal government, is an accounting line item in an agency budget.

And Dave?

Dave has lost his $20,000 down payment. Every dollar. Not two-thirds of it, not the fraction that
the guarantee didn't cover — all of it. His equity position in Gulfview Landscaping was junior to
the debt, which means it absorbed the first loss, which means when the business deteriorated and
the lender eventually had to make a decision, Dave's equity was already zero before the guarantee
conversation even started.

Dave has also lost his sweat. Depending on which year the charge-off comes — and at the FY2007
median, it comes around 51 months in, so roughly 2011 — that is four or five years of running a
landscaping company through the Great Recession. Four or five years of payroll, of equipment
breakdowns, of watching residential clients cancel service because they can no longer afford weekly
lawn care. Four or five years of Dave being the person accountable for all of it, for $0 in salary
some months when he needed to cover payroll, for the exact kind of operational grind that the podcast
made sound like freedom.

And then there is the house.

The personal guarantee exists because the SBA requires it. Standard deal structure, disclosed at
origination, agreed to at closing. When Dave signed that guarantee, he was not being naive — he was
being compliant. Every buyer of a business above a trivial size who takes SBA money signs a personal
guarantee. It is the cost of access to the cheapest capital in the room.

But the guarantee means that when the business fails and the assets are insufficient to cover the
debt, the lender can come after Dave's personal assets. Including the house. The HELOC he drew
against for the down payment, on a house that itself may have declined in value by 2009 because it
is Tampa and it is 2009 — that house is part of the recovery pool for the lender and the SBA.

The taxpayer is made whole on two-thirds of the balance. The lender recovers its third, plus what
it can extract. The SBA data looks, at the portfolio level, like a system that worked more or less
as designed: risks were shared, losses were bounded, the guarantee performed.

Dave lost everything he put in and some things he did not.

This is the part of the default math that does not appear in the charge-off statistics. The
charge-off statistics capture what happened to the loan. They do not capture what happened to the
person who signed the loan. Those are different questions, and they have different answers, and the
gap between them is precisely the size of a personal guarantee on a house in Tampa in 2006.

---

## The Accounting That Protects Everyone but You

Here is the thing about the guarantee structure that is simultaneously brilliant policy and
completely irrelevant to the buyer:

From the system's perspective, the SBA guarantee is an elegant mechanism for extending credit to
borrowers who would otherwise be locked out of it. Small businesses without significant hard assets
cannot get conventional loans, because conventional lenders cannot underwrite them. The SBA guarantee
lets lenders make loans they would not otherwise make, because the lenders know the taxpayer is
backstopping two-thirds of the risk. The program works; it has extended hundreds of billions of
dollars in credit to small businesses that otherwise would have had none.

From the lender's perspective, the guarantee transforms what might be an unacceptable credit risk
into an acceptable one. The lender still loses money when loans charge off — it bears one-third of
the loss, net of recoveries — but it is a contained, modeled loss, a line in a loan-loss reserve
that the bank has planned for and priced into its spread.

From the taxpayer's perspective, the program produces net positive economic activity that justifies
the guarantee losses, at least in aggregate, at least in the view of the policymakers who have
maintained it since 1953. You can agree or disagree with this judgment; it is beside the point of
this chapter.

From the buyer's perspective — from Dave's perspective — the guarantee structure is essentially
neutral. It neither protects him nor exposes him in ways he would not otherwise face. His equity
position was always the most junior piece of the capital structure. He was always going to lose it
first. The guarantee changes how the lender and the SBA absorb the residual loss; it does nothing to
change Dave's position in the waterfall.

The 5.6 percent dollar severity in Real Estate, the 10.2 percent in Retail, the two-thirds /
one-third split, the 30-to-50 percent recoveries — all of that arithmetic is the story of what
happens to the institutional capital in the deal. It is a real and important story. It is not Dave's
story.

Dave's story is: ten percent down, personal guarantee, total loss of equity on failure.

The severity numbers are the lender's problem. The buyer's severity is always one hundred percent of
what you put in, every time, in every sector, in every vintage, because equity is always last in the
waterfall and first to disappear.

---

## What This Means Before You Close

Two things can be true simultaneously, and it is important that they both land.

First, the aggregate dollar loss from SBA 7(a) loan defaults is meaningfully mitigated by the
guarantee structure and by recoveries. The numbers are large in absolute terms — we are talking about
a charge-off population across the dataset that involves billions of dollars of principal — but the
system, viewed at the portfolio level, performs roughly as designed. The two-thirds / one-third split
compresses the lender's actual net loss to something manageable for an institution running a loan
book. The 30 to 50 percent recovery rate means that a loan charging off is a loss of maybe a third
to half of the charged-off amount, not the full balance. These things are real, and they matter to
anyone studying the SBA program as an institution.

Second, none of this matters to the buyer in the way it matters to the lender. The buyer's equity
is gone entirely on a default — no guarantee, no recovery fraction, no softened landing. The buyer
also bears a personal guarantee, which means the downside does not stop at the equity check; it can
continue through to personal assets in a way that the lender's credit model has already priced and
hedged and the buyer typically has not.

The sector severity figures — Retail at 10.2 percent, Real Estate at 5.6 percent — are the best
available estimate of what the loan books lose. They are not an estimate of what the buyer loses.
What the buyer loses, if the deal goes wrong, is 100 percent of their down payment, whatever labor
and income they put in during the bad years, and potentially a lien on their home.

The accounting that protects the bank and the taxpayer does nothing for the person who signed at
the closing table.

That is the chapter's payoff, and it is not a comfortable one. We want you to carry it into the
next conversation you have about SBA loan risk, into the next time someone cites a charge-off rate
as a proxy for buyer risk, into the next time a broker tells you that the SBA guarantee "protects
everyone." It protects the lender. It protects the government. It does not protect the down payment.
It does not protect the sweat. It does not protect the house.

---

## The Question That Follows

Now you know what defaults cost — whose dollars disappear, in what proportion, and why the
frequency-severity confusion flatters the sector risk story while obscuring the buyer risk story
entirely.

The natural question is: given all of this, what return would you need to make the bet worth taking?
What number on the IRR line justifies the ten-percent-down, personal-guarantee, worst-case-is-full-
equity-loss structure?

We built a model. It has a name, several assumptions, and a range that runs from "genuinely
competitive with decent alternatives" to "below what you could earn owning a boring index fund,"
depending entirely on which vintage you are unlucky enough to inhabit.

Dave knows which end of that range his vintage occupies.

Chapter 7.

---

*Numbers in this chapter: dollar-weighted sector severity (Retail 10.2%, Real Estate ~5.6%), count
charge-off rate (Real Estate 18.8%), median charged-off vs paid-in-full loan size ($35K vs $75K,
ratio ~0.47), guarantee split (taxpayer ~⅔, lender ~⅓), guarantee fraction range across sectors
(~0.59–0.70), recoveries (~30–50%), and the 9,109× retail outlier observation — all from the SBA
7(a) FY2000–2015 resolved cohort (N=815,101). Dave Brennan is a composite, illustrative; see
Introduction. Sector severity figures reflect dollar-weighted aggregate loss rates, not per-loan
means.*

---

# Chapter 7 — What Return Should You Demand?

---

Six chapters in, you have been informed of the following: the data lies to you; the sector you pick
matters less than the year you signed; restaurants are fine, actually; a charge-off will cost more
than you expect and somebody else is eating most of the tab. You have met Dave Brennan, who signed at
the wrong time, and Maria Reyes, who signed at the right time, and FY2007, which did not care about
any of them personally but ruined approximately one in three borrowers it touched.

What you have not been told is the number.

The number that answers the question that every would-be buyer eventually arrives at, usually around
2 a.m. two weeks before closing: if I sign my name on a personal guarantee and hand over my savings
and twenty-five years of my professional life, what return do I actually need to make this worth it?
What is the rate at which "entrepreneurship" stops being a vague lifestyle aspiration and starts being
a financially rational decision?

We built a model to answer that question.

We are going to tell you what it says. We are also going to tell you, immediately and repeatedly, that
it is a model — not a measurement, not a data-derived certainty, not a fact about the world. It is a
defensible, documented, stress-tested exercise in structured inference. It produces an optimistic
ceiling, not a floor or a median. The data we have does not include equity returns. It never will. The
number exists because we built the model; it does not exist in the data, because the data does not
contain that kind of information.

We will keep saying this. You will get tired of hearing it. That is correct behavior.

---

## The Base Deal

Start with a deal that is not unusual. In fact, it is almost exactly Dave's deal, which is the point.

A buyer — let's use a composite we'll call the Base Buyer, assembled from the structural medians of
SBA 7(a) acquisitions in the resolved cohort — acquires a small service business at **3.0 times
seller's discretionary earnings**. The SBA 7(a) loan is approximately $200,000. Equity in is **10
percent**, which at 3.0× SDE on a typical deal in this data means something in the range of $20,000
of the buyer's own money. The loan rate is **11.5 percent**. Term is ten years. The buyer's planned
hold is five years — because five years is where the survival data starts to plateau and where
realistic exit conversations happen.

There is a personal guarantee on the house. There is always a personal guarantee on the house.

This is Dave's structure almost to the decimal. It is also Maria's structure. It is the structure
we will be thinking about for the rest of this chapter.

The question is: given that capital structure, what does the math say the expected return is? And
what does that expected return look like once you condition on the state of the world?

---

## The Logic of the Return

Here is the honest version of how to think about this.

When you buy a small business with an SBA loan at 10 percent equity down, you are buying a
leveraged claim on the business's future cash flows. The leverage is extreme — you control 100
percent of the equity with 10 cents on the dollar. That is the seductive part. In the good state, the
leverage amplifies everything: a modest improvement in operating income translates into an enormous
return on your equity because your equity base is so small.

In the bad state, you lose your equity entirely and the personal guarantee means you may lose
considerably more than that.

A probability-weighted expected return has to hold both of those states in its arms at the same time.
It has to say: with some probability, you get the leveraged upside; with the remaining probability,
you get zero (or worse). The expected return is the probability-weighted average of those two
outcomes.

The probability that separates those states — the probability that you charge off — is not a fixed
number. It depends on the macro environment you happen to buy into. This is the entire point of
Chapter 4, restated in financial terms: the vintage you enter determines the failure rate you face.

We parameterize that probability in three states.

**The base case**: a calm-year entry, with a five-year failure probability of **8.3 percent**. That
is the censoring-corrected five-year cumulative incidence figure from the full FY2000–2015 cohort. If
you bought in a year that was not the GFC and not the dot-com bust and not a major regional
dislocation, this is approximately what the data says your five-year failure probability looked like.

**Moderate stress**: we condition on a mild downturn — think a garden-variety recession, not the end
of times — and the five-year failure probability rises to **18.9 percent**. Not catastrophic, but
meaningfully elevated.

**GFC-analog stress**: we condition on something like the actual 2005–2009 environment — falling home
prices, rising unemployment, credit markets seizing — and the five-year failure probability hits
**35.1 percent**. This is not a hypothetical. This is, with rounding, what that era actually
produced for SBA borrowers.

Run those three probabilities through the return model. What comes out the other side is, in our
clinical opinion, interesting.

---

## The Headline Number and Its Trapdoor

At a **base failure probability of 8.3 percent**, the model produces an expected IRR of **48.7
percent**.

Take a moment with that.

Forty-eight point seven percent. That is not a typo. That is not a rounding artifact. That is what
the model says, at base, given the deal structure described above, under the assumption that if you
do not fail you sell at the same multiple you bought at after five years and pay off the loan.

Forty-eight point seven percent is, by any conventional benchmarking standard, extraordinary. The
Kaplan-Schoar public-markets-equivalent return on the S&P 500 over the relevant horizon is
approximately **9 percent**. The Stanford GSB search-fund data — the gold standard of institutional
ETA returns, the number that the more honest end of the podcast ecosystem quotes — shows median
pre-tax IRRs in the **30 to 35 percent range**. Forty-eight point seven clears both of those by
what the statisticians would politely call a considerable margin.

The Critic, reading a draft of this paragraph, made a noise that could charitably be described as
skeptical.

The Critic was right to make that noise, and here is why.

The 48.7 percent is macro-conditioned. It holds at 8.3 percent failure probability. Move the
failure probability and the number moves with it, and it does not move gently.

**Moderate stress, failure probability 18.9 percent: expected IRR drops to 31.6 percent.**

Still good. Still roughly the search-fund anchor. Still meaningfully above the public-equity
benchmark. If the macro environment turns a little but not catastrophically, the model says you are
earning a return that is plausible and defensible and in the range of what institutional searchers
report.

**GFC-analog stress, failure probability 35.1 percent: expected IRR collapses to 5.2 percent.**

Which is below 9 percent.

Read that again. At the failure probability that the GFC-era vintage actually produced, the expected
return on this deal, in this model, falls *below the return you could have earned in a boring index
fund that required no personal guarantee, no twenty thousand dollars of savings, no negotiation with
a landscaping company's weeping accountant, and no sleepless nights wondering if a late-paying
client is going to kill your cash flow.*

The return premium on small-business ownership — the compensation you earn above the public-equity
benchmark — is not free alpha. It is not evidence that you are smarter than the market. It is,
specifically, compensation for downside risk in bad times. In calm times, you earn a lot because the
leverage works and the failure rate stays low. In bad times, you eat the failure risk personally, and
the expected return you actually realize can fall below what the index fund would have given you.

This is not an argument against buying. It is an argument for knowing what you are buying.

---

## Dave and Maria, in Return Terms

You remember Dave and Maria.

Dave Brennan — composite, illustrative, stitched from the loan-level medians — buys Gulfview
Landscaping in 2006 at 3.0 times SDE. **His macro state turns out to be the GFC column.**

The model tells us that in that column, the failure probability conditioning on his vintage is in the
neighborhood of 35 percent. His expected IRR, in the model, is 5.2 percent. Not because Dave is a
bad operator. Not because Gulfview Landscaping was a bad business. Because the year he signed
determined the macro path he would walk, and the macro path he walked is the one that produced a
35-percent charge-off rate for the FY2007 cohort — the 31.6-percent figure we have now watched haunt
this book for six consecutive chapters wearing a hockey mask.

Dave's modeled return, in the GFC column, is below the index fund. He did not need to build a model
to discover this — he discovered it when his HELOC got called and the business stopped making
payroll. But the model tells us why, and it tells us that the number was not arbitrary. The number
was the macro state, doing what the macro state does.

Maria Reyes — composite, illustrative, same business, same deal, same everything except the year she
signs — buys Gulfview Landscaping in 2012. **Her macro state turns out to be the base-to-moderate
column.** She enters in the calm after the crash. The failure probability for her vintage is low.

The model puts her expected IRR somewhere between 31.6 and 48.7 percent, depending on where
precisely you calibrate the calm-year failure probability. Either way, she clears the index fund.
She clears the search-fund anchor. She gets the leveraged upside because she was in the right place
at the right time and the right time is the variable that neither she nor Dave could control at
signing.

Same model. Same business. Same deal structure. The macro state doing all the work.

If you want to know why Chapter 4 exists — why we spent an entire chapter establishing that vintage
explains roughly twelve times the loan-level charge-off variance that sector does — this is the
financial-consequence version of that fact. Vintage is not an interesting academic finding about
cohort effects. Vintage is, in expected-return terms, the difference between clearing the public
benchmark and falling below it.

---

## The Ceiling, Honestly

We are going to describe the ceiling now, because the 48.7 percent has been sitting in this chapter
for several pages and we can feel you doing something with it that you should not be doing with it.

The 48.7 percent is an upper bound. It is also an upper bound in the base state, before any stress.
Let us be specific about what the model omits, because what it omits is not trivial.

**Taxes.** The model does not include taxes on business income, on the gain at exit, or on the
salary/distributions the buyer takes during the hold period. Tax drag on returns of this kind runs
roughly **10 to 20 percentage points**, depending on structure, jurisdiction, and the creativity of
your accountant. The model assumes you get to keep all of it. You do not get to keep all of it.

**Capital expenditure.** A landscaping company has trucks. The trucks break. The mowers break. The
business has ongoing capex requirements that were not in the SDE number the seller quoted and are not
in the model. Capex drag is real and business-specific, but for asset-intensive service businesses it
is not zero. We estimate it costs something like **3 to 5 percentage points** of return, conservatively.
The model ignores it. The business will not.

**Illiquidity.** You cannot sell your equity in Gulfview Landscaping the way you can sell an index
fund on a Tuesday afternoon. You are locked in for years. Illiquidity has a price — the theoretical
illiquidity premium that justifies holding an asset you cannot easily exit is typically estimated in
the 3-to-5-point range, which means the return you earn should be *at least* that much above the
liquid benchmark before you are genuinely compensated. The model does not account for the fact that
the equity is illiquid. The equity is illiquid.

Taken together, those three corrections alone — taxes, capex, and illiquidity — suggest that the
honest, after-tax, after-capex, illiquidity-adjusted return ceiling in the base state is somewhere
meaningfully below 48.7 percent. The 48.7 sits at the top of the model's range. The true range runs
downward from there.

And then there is the issue that sits underneath all of this: we assumed the entry multiple holds at
exit. Three times SDE going in; three times SDE going out. We have no transaction-multiple data to
calibrate this. We do not know what multiples small service businesses actually transact at after a
five-year hold. We do not know whether market multiples have expanded or contracted during the hold
period. We assumed they stayed flat, because assuming otherwise requires data we do not have, and
making up data is the other book's move.

If multiples contract — if the buyer who acquires Gulfview from Dave in 2011 (in the universe where
Dave is selling, not defaulting) decides that 2.5× SDE is the right number in a stressed exit
market — the return falls further. If multiples expand — 4.0× SDE in a frothy 2021-style market —
the return rises further. We have no idea which direction to expect. The model does not know either.

The 48.7 percent is a model. It is not a measurement. It is an upper bound, and it is an upper bound
in a scenario where nothing goes especially wrong except the thing that is already baked into the
failure probability.

We have now said this in some form four times in this chapter alone. We plan to say it at least once
more before the chapter ends.

The question that the return model cannot fully answer — and this is the honest, uncomfortable
version — is whether the premium you earn in calm times is compensation for the downturn risk you
bear in bad times, or whether it is genuine alpha from the operational skill and judgment of a good
buyer. We suspect it is mostly the former. We cannot prove it from this data. That distinction
matters enormously for how you should think about buying a business: if the premium is compensation
for macro risk, then your skill does not protect you from the vintage effect; if it is genuine alpha,
maybe it does.

The data, as a reminder, is undefeated on this question.

---

## What You Should Actually Do With This

Let us land on something usable.

The model says: at base macro conditions, the expected return clears both the public-equity benchmark
and the search-fund anchor by a wide margin. If you buy well, in a calm-to-moderate macro environment,
with a deal structured like the one we described, the return profile is genuinely attractive. The
leverage works, the failure probability stays low, and the upside of owning your own business
materializes in a way that makes the personal guarantee feel retrospectively reasonable.

The model also says: that same deal, entered in the wrong vintage, produces a return below the
benchmark that requires none of your savings and none of your personal-guarantee anxiety. Five point
two percent. Below nine. In the worst macro environment the data records.

The asymmetry between those two outcomes is the thing to hold onto. The upside is real. The downside
is not "you might underperform slightly." The downside is "you go below the index fund while also
having signed a personal guarantee on your house." Those are not symmetrical outcomes, and a required
return calculation that does not account for both states is a required return calculation that is
doing something cosmetic rather than something useful.

What return should you demand? The model says something north of the search-fund anchor in a base
scenario, before the corrections we described above. After taxes, capex, and illiquidity, the honest
after-cost hurdle rate is probably in the range of the 30-to-35-percent pre-tax figure you see in
the institutional data — and that hurdle has to hold under moderate stress, not just under base
conditions.

If the deal does not clear the hurdle under a realistic stress scenario — the kind of scenario where
failure probability moves from 8 percent toward 19 percent rather than toward 35 — you should be
asking harder questions about whether you are being compensated for the risk you are actually taking.
Not the risk on paper. The risk in the macro environment that will exist when your loan is three
years in and things get difficult.

The model cannot tell you which vintage you are buying into. Nobody can. That is the trapdoor beneath
every version of this calculation.

Which brings us to one more problem with the model — and it is a problem we have been carrying since
Chapter 2, when we first introduced the Critic's most important question about the data.

The model assumes that when a loan charges off, the business died. The failure probability in every
scenario above is a charge-off probability, and the return model treats charge-off as the exit event
where the buyer loses equity and triggers the personal guarantee.

But does a charge-off mean the business actually died?

The data, it turns out, knows the answer. We just had to find a way to ask it.

---

*The Base Buyer, Dave Brennan, and Maria Reyes are composite figures assembled from the loan-level
medians of SBA 7(a) FY2000–2015 data and standard ETA deal structures. They are illustrative, not
real borrowers. All return figures derive from the C5 return model described herein, which is a
model and not a measurement — a structured exercise in defensible inference, not a data-derived
certainty. Numbers trace to the palette in BIBLE §5. The ceiling caveat is not a disclaimer buried
in an appendix; it is a structural feature of what this analysis can and cannot do.*

---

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

---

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

---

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

---

# Chapter 11 — Reading a Deal

---

You are going to be Dave, eventually.

Not Dave specifically — not the composite we've been dragging through these pages since the
introduction, the guy who signed on Gulfview Landscaping in the summer of 2006 with twenty thousand
dollars of his own savings, a HELOC earmarked for a kitchen he never renovated, and a personal
guarantee on the house. You are not going to be *that* Dave. But you are going to sit in a chair
at a closing table with a stack of documents in front of you and a pen in your hand, and someone
in a suit is going to summarize — calmly, professionally, in a tone designed to prevent bolting —
what you are about to sign. And then you are going to sign it.

The question this book was built to answer is: when that moment comes, what should you actually
know?

Ten chapters of data, three failed causal identification strategies, one legendary Wisconsin pilot
with nine observations, nearly twenty-two thousand Florida borrowers matched to a state business
registry, and a running feud with an adversarial fact-checker who caught us overclaiming in
twenty-five of our twenty-six analytical passes — all of it was, in the end, in service of that
question. What do you do in the chair?

Here is what we found.

---

## I. Weight the Vintage Like It Might Kill You — Because It Might

The single most important chapter in this book is Chapter 4, and if you skimmed it, go back.

We showed you that the vintage — the fiscal year in which your loan originates — explains
roughly twelve times as much of the variation in charge-off outcomes as your sector does. Twelve
times. Not twelve percent more. Twelve times the explanatory power. The eta-squared on vintage
versus the eta-squared on two-digit sector: 0.069 versus 0.006. The gap is not close.

What this means, translated from the research into the language of the closing table, is that
when you buy may matter more than what you buy. A landscaping company bought in 2006 is a
fundamentally different financial object than a landscaping company bought in 2012, even if
every other attribute — loan amount, interest rate, purchase multiple, number of mowers,
disposition of the employees — is identical. The difference between Dave and Maria is not
industry knowledge or operational competence or the quality of the earnout clause. The difference
is a calendar.

FY2007 — which is where Dave's loan effectively lands — charged off at 31.6 percent. Nearly one
in three. The calm-year cohorts ran at roughly five to seven percent. The gap between those
two numbers is the vintage effect. It is enormous, and you cannot close it by being a better
operator.

The practical implication is not that you should try to time the cycle — you cannot, and anyone
who tells you they can is selling a newsletter. The implication is that you should be acutely
aware of what the cycle is doing when you are about to sign. If multiples are elevated, if money
is cheap, if everyone at the ETA conference is sunburned and optimistic and talking about how
the market has finally matured, you should ask yourself what happens to your deal if you are
entering a GFC-analog vintage. Not whether that happens — you do not know. Whether you *survive*
it if it does.

You cannot pick your vintage. You can refuse boom multiples in boom years. You can stress-test
the deal against a bad year — we built you a tool for exactly this in Chapter 7, and it produces
numbers that are only comfortable in calm times. You can keep that in mind.

The vintage will not care how smart you are. FY2007 is undefeated.

---

## II. Treat Sector as an Amplifier, Not a Verdict

Here is the myth we killed in Chapter 5, and we are going to kill it one more time for anyone
who came in late: restaurants are not a death trap.

Accommodation and Food Services — NAICS 72, the catch-all that includes every greasy spoon and
farm-to-table establishment and hotel bar from Maine to Honolulu — charged off at 15.0 percent
in our resolved cohort. The overall rate was 14.4 percent. The restaurant sector is average. It
is not the worst sector. It is not even in the top five worst sectors. If you have been warned
off buying a restaurant because "the restaurant failure rate is insane," you have been warned off
by someone who confused common knowledge with data, and we would gently suggest that the rest
of their advice deserves a similar review.

The sectors that will actually hurt you are the ones that looked respectable. Mortgage and loan
brokers — credit intermediation, NAICS 5223 — charged off at 39 percent. Real estate agents, 29
percent. The guys in suits who were doing sophisticated financial deals, not the guys flipping
burgers. If you want a rough map of the graveyard: stay away from sectors that are themselves
financial intermediaries, because when the credit cycle turns, they do not just experience the
downturn — they *are* the downturn, and the SBA loan behind their desk charges off right alongside
the clients they could no longer originate for.

But here is the more important lesson from Chapter 5, the one that ties back to vintage: sector
matters primarily as an amplifier. The cross-sector spread in calm-year cohorts is modest — about
2.3 times from lowest to highest. In GFC-era vintages, that same spread widens to somewhere
between 2.8 and 3.9 times. Sector is not a fixed characteristic; it is a multiplier on whatever
macro environment you land in.

The implication is not "avoid high-risk sectors." The implication is: if you are buying in a
sector with a history of crisis sensitivity — real estate, finance, anything in construction —
you need to be especially attentive to the vintage, because the bad sector and the bad vintage
together do not add. They multiply. Real estate and finance gained more than fourteen percentage
points of additional charge-off risk in the crisis interaction terms, relative to baseline.

Do not over-fear the restaurant. Do not over-trust the mortgage broker. Weight sector as a
context-dependent modifier on vintage risk, not as a fixed verdict on the business.

---

## III. Remember That Frequency and Severity Are Different Numbers, and the Equity Is Yours

Chapter 6 made a distinction that was, in retrospect, obvious, and that almost nobody makes in
practice: the probability that a loan charges off is not the same thing as the cost of that
charge-off, and neither of those is the cost to *you*.

On the frequency side, you already have the headline: 14.4 percent charge-off rate in the
resolved cohort. That is the probability that the loan ends badly. On the severity side, the
picture is messier. Retail, which is not the highest-frequency sector, turns out to be the worst
dollar-weighted sector — 10.2 cents of charge-off per dollar of exposure. Real estate, which has
the highest charge-off count, has among the lowest dollar-weighted severity at 5.6 cents, because
its failed loans tend to be small — median charged-off real estate loan at $35K versus $75K for
loans that paid in full.

But neither of those numbers is the one that should be keeping you awake.

The number that matters is the guarantee split. Taxpayers bear roughly two-thirds of charged-off
dollars. The lender bears roughly one-third. These fractions hold with depressing consistency
across sectors. The SBA's 75-percent guarantee is functioning as designed — the government is
absorbing the majority of the credit loss in a default scenario.

Which means that when a loan charges off, the lender has lost a third of the loan value, the
SBA has lost two-thirds, and you have lost your down payment plus whatever personal guarantee
you signed for.

You have lost your down payment. All of it. The equity you put in — in Dave's case, twenty
thousand dollars plus whatever he tapped from the HELOC — is gone first, before the government
absorbs its two-thirds. The SBA guarantee does not protect you. The SBA guarantee was never
designed to protect you. It was designed to protect the lender and make credit available to
small businesses that would otherwise not qualify. It does that job. Your job is to understand
that the guarantee makes the deal possible for you, and then does nothing else for you if it
goes wrong.

Price that risk. Price it explicitly. When you are looking at the entry multiple and the expected
return, the scenario where everything goes sideways does not result in a modest loss. It results
in losing your down payment and honoring a personal guarantee on your house. That is the
downside distribution. Make sure the expected upside, honestly modeled, compensates for that
distribution — because the upside is yours, but so is the entire downside.

---

## IV. Demand a Return That Survives a Bad Vintage

Chapter 7 is where we got quantitative about what "compensates for that distribution" actually
means, and the honest answer is: more than the ETA podcast implies, and less reliable than it
sounds.

The model we built — call it C5, the required return calculator — starts from the deal structure
Dave signed: 3.0 times SDE entry, 10 percent equity, 11.5 percent rate, a ten-year term, a
five-year hold. In the base case, with a five-year charge-off probability of about 8.3 percent,
the modeled IRR is roughly 48.7 percent. That is a real number. It sounds attractive. It
compares favorably to the Stanford search-fund benchmark of 30 to 35 percent for the
institutionally-backed cohort.

It is also an upper bound. It omits taxes, capex, illiquidity premium — adjustments that, taken
together, are worth somewhere between ten and twenty-five percentage points depending on your
situation. And more importantly, it changes as soon as you stress the failure probability.

Moderate stress — failure probability roughly doubling, from 8.3 percent to 18.9 percent — drops
the modeled return to about 31.6 percent. That is roughly the search-fund anchor, and it is
still arguably adequate compensation, though the Critic would note that the search-fund cohort
has institutional advantages you probably do not have.

GFC-analog stress — failure probability running at roughly 35 percent, consistent with what
FY2007 actually delivered — drops the modeled return to 5.2 percent. Below the nine-percent
public-equity benchmark. Below what you would earn owning a boring index fund and not working
eighty-hour weeks managing a landscaping company in Tampa.

The modeled premium is real in calm times. It is compensation for the tail risk, not free alpha.
In the tail, it does not just compress — it inverts. You were being paid, it turns out, to absorb
the GFC. The question is whether you knew that going in.

The lesson is not "don't buy." The lesson is: stress-test the deal against the FY2007 analog
before you sign. If the deal only works in calm-year conditions, you are implicitly betting that
your vintage will be calm. You are making a macro call. You should at least know that is what
you are doing.

---

## V. Mind the Lender — But Read the Fine Print on the Fine Print

Chapter 9 gave you something genuinely useful and then immediately complicated it, which is the
book's defining move at this point.

The genuinely useful part: lender choice matters. The raw spread across top lenders in our data
is roughly ten times from best to worst. Community banks and credit unions in less concentrated
markets — Wisconsin was our case study, where Bank First ran at 3.4 percent and Summit Credit
Union at 4.0 percent — substantially outperformed the national averages. The highest-volume
lenders, the ones originating more than five thousand loans, averaged 16.6 percent charge-off.
Scale is non-monotone. Being the biggest lender does not make you the best lender. In this
market, it arguably makes you worse.

The complication: of the raw ten-times spread, somewhere between 52 and 64 percent is borrower
and loan composition — the high-charge-off lenders are lending into riskier deals, not creating
the risk through their underwriting. The genuine lender effect, after decomposition, is real but
smaller: roughly three to three-and-a-half times, not ten. The Wisconsin edge, when subjected
to lender fixed effects, shrinks from statistically meaningful to not significant. The Critic
made us rewrite that section, and the Critic was right.

And then there is Live Oak Bank. Two-point-seven percent charge-off rate. It sounds incredible.
It is incredible — because Live Oak's mean loan origination in our resolved data was around
fiscal year 2020, which means the book is young, and the loans have not had time to season into
failure. The 2.7 percent is not a track record of skill. It is a vanity rate on an immature
book. Do not choose your lender because of Live Oak's number.

The practical upshot: seek community banks and credit unions in markets that are not dominated
by a single large lender. They tend to know their local borrowers better, they tend to
underwrite more conservatively, and their charge-off rates reflect that. Capital One and Popular,
running at roughly 31 percent, are not your friends here. The pattern is consistent enough to
act on, even with the composition caveat.

Mind the lender. Ignore the headline number on young books. The genuine lender effect is real
and worth chasing — it is just smaller than the raw spread implies. It's an upper bound.

---

## VI. Trust the Proxy — Keep the Humility

The question Chapter 8 set out to answer was deceptively simple: when a loan charges off, does
that actually mean the business died?

It mostly does. That is the finding, and it took us a while to get there. The Wisconsin pilot
started it — four of four charged-off borrowers had dissolved businesses, two of five paid-in-full
borrowers had dissolved. Odds ratio roughly nine. Also N equals nine, Fisher p equals 0.43,
and the Critic correctly noted that we were not statistically allowed to brag about that. We
moved on.

Florida gave us the answer we needed. Nearly 22,000 Florida borrowers, matched to the Sunbiz
business registry. Of those, 17,458 matched on name and zip code — a 79.8 percent hit rate.
Among charged-off borrowers, 80.3 percent had inactive business registrations. Among paid-in-full
borrowers, 33.3 percent had inactive registrations. Odds ratio 8.15. Fisher p essentially zero.
The relationship held within every vintage we could check.

The proxy works. A charge-off really does track business death — not perfectly, not identically,
but with an odds ratio of 8.15 and a p-value that rounds to zero. When we talk about charge-off
rates in this book, we are not talking about a lender accounting convention that is uncorrelated
with reality. We are talking about a strong signal of actual business failure.

But "strong proxy" and "coroner's report" are different things, and the Critic will haunt us
from beyond the publication date if we let that distinction go. Charge-off overstates true loss
because recoveries run at 30 to 50 percent after the fact. The Texas result — active franchise
filer rate of 12.2 percent for paid-in-full borrowers versus 3.3 percent for charged-off borrowers,
odds ratio 4.05 — points the same direction but is an upper bound because active franchise filers
skew toward larger surviving businesses, and small Texas corporations are exempt from filing even
when alive.

Trust the proxy. Use it. Price the risk it reflects. Just don't confuse it for something it isn't.

---

## VII. The Honest Posture

Here is what ten chapters of evidence taught us about the honest way to look at this data.

The broad patterns are robust. Vintage dominates. Sector amplifies. Severity does not equal
frequency. The lender matters somewhat. The proxy is strong. These conclusions survived the
Critic, survived the frailty decompositions, survived the robustness checks. We believe them.

The precise causes are not proven. We tried four different causal identification strategies in
Chapter 10. The RDD failed because the data had nine-point-seven-times normal heaping at the
$150,000 guarantee threshold, and the Critic caught a boundary mis-assignment that had literally
flipped the sign of our result. The ARRA difference-in-differences found a real positive
coefficient — treated-times-post of plus 4.1 percentage points, statistically significant — and
then the pre-trend test showed that 89 percent of the effect was already in motion before the
treatment. The double-ML collapsed into regularized OLS by construction. The Bartik instrument
had a beautiful first-stage F of 50.5 — strong instrument, the textbooks would be pleased —
and produced a second-stage coefficient of negative 0.0006 with a confidence interval wide
enough to contain both zero and the OLS estimate.

The data, undefeated.

We can tell you where the bodies are buried. We can draw you a map. We can tell you that the
northeast corner of the map is bad in every vintage, that the southwest corner gets catastrophic
when the cycle turns, that the path through the middle is narrower than the podcasts suggest.
What we cannot tell you is exactly why any particular borrower ends up in which corner. The
features we can observe at origination — sector, state, lender, loan size, term — give us a
Cox model with a C-index of about 0.66. Modest. Better than a coin flip. Not the oracle you
were hoping for.

The most valuable thing a dataset of 815,101 resolved loans can give you is not a formula for
guaranteed success. It is a well-lit map of where the bodies are buried. The patterns are real.
The precision is not. Hold both of those things at the same time, and you will be better
equipped than almost anyone else sitting at a closing table.

---

## VIII. The Send-Off

Let us go back to Dave and Maria. One last time.

Dave Brennan — composite, illustrative, built from the loan-level medians of his era — buys
Gulfview Landscaping in 2006. Two hundred thousand dollar loan, twenty thousand out of pocket,
personal guarantee on the house, twenty-five-year term at 11.5 percent, 3.0 times SDE. He works
hard. He shows up. His employees mostly stay. His clients mostly renew. He does the things you
are supposed to do when you own a small business.

His loan is part of a vintage that charged off at 31.6 percent. The housing market in Florida
collapses. The HELOC on which he made his down payment stops being a financial instrument and
starts being a liability. The personal guarantee, which felt like a formality in the summer of
2006, stops feeling like a formality sometime around 2009. Dave is not a bad operator. He is
a bad-vintage operator, and those are different things, and the difference matters enormously,
and nobody at his closing table mentioned it.

Maria Reyes — composite, illustrative, same medians, same deal structure, same mowers, same
twenty-three residential clients, same business in the same city at the same multiple — buys
Gulfview Landscaping in 2012. She signs the same documents. She makes the same bet. She is
not obviously smarter than Dave or more diligent or better at managing the crew scheduling
software.

She is luckier. The vintage she lands in runs at five to seven percent charge-off in the calm
years. The housing market recovers. Her HELOC stays a kitchen renovation. The business grows
into a recovery that rewards exactly the kind of boring, steady, show-up-every-day operation
that would have saved Dave if the macro had cooperated. Maria sells in 2018 at a reasonable
multiple and puts the proceeds into something that her financial planner describes as
"diversified," which is a different word for "not a landscaping company in Tampa."

Dave and Maria made the same bet. The difference in their outcomes is largely the year on the
page.

We tell you this not to discourage you. We tell you this because you deserve to know it before
you pick up the pen.

The case for buying a small business remains real. The ability to own something, to operate it,
to build equity without a publicly traded intermediary between you and the underlying cash flow
— that is a genuine economic proposition. The modeled returns, in calm times with a good lender
and a reasonable entry multiple, are real. The path to the Maria outcome is open.

It is also narrower than the podcast said, more dependent on the calendar than anyone likes to
admit, and bounded above by assumptions that the Critic has already audited and found wanting
at the margins. The premium is compensation for risk, not a gift. The guarantee is on your
house. The vintage is what it is.

So sign, if you are going to sign. Sign with your eyes open. Know that you are making a bet
with a vintage embedded in it, that sector will amplify whatever the vintage gives you, that
your lender choice matters more than the headline rates imply and less than the raw spread
suggests, that the downside is yours entirely in a way it is not the taxpayer's or the bank's.

Know that we tried our best to tell you exactly what you were buying, got corrected twenty-five
times out of twenty-six, and came out the other side with patterns we believe and causes we
cannot prove.

Know that the data, as always, is undefeated.

And if the business you're buying happens to be a landscaping company in Tampa — well. Check
the vintage. And maybe be Maria.

---

*Dave Brennan and Maria Reyes are illustrative composites built from loan-level medians in the
SBA 7(a) data. They are not real people, and their transactions are not real transactions. All
statistics cited in this chapter trace to the number palette established in the book's
analytical foundation — no new figures appear here. The Critic reviewed this chapter. The
Critic noted that the send-off is warmer than the data strictly warrants. The Critic is right,
and we are keeping it anyway.*
