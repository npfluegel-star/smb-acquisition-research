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
