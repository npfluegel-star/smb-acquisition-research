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
