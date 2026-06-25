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
