# What Are You Actually Buying? The Economics of Small-Business Acquisition

*Practitioner guide — same truth as the working paper, narrative form. Every number traces to a
reproducible script in /analysis and a tiered, adversarially-crosschecked entry in FINDINGS.md.*

## Ch.1 — The asset class nobody priced
Buying a small business sits in a gap. The economics literature on firm dynamics tells you how often
businesses are born and die in the aggregate; the search-fund/ETA world advertises 30%+ IRRs from a
selected, well-coached slice. Neither tells an ordinary buyer-with-an-SBA-loan what they're actually
taking on. This book uses the one place that records ~2 million of these deals at loan level — the
SBA 7(a)/504 FOIA data — to put numbers on the risk, the loss, and the return. **What it can tell you:**
how often these loans go bad, when, in what sectors and vintages, what a default costs, and — newly —
whether the loan record actually tracks the business behind it. **What it cannot:** your equity return
(no transaction or exit data exists here), or a guarantee that the SBA-borrower population looks like
your deal (it's a selected, underwritten group). We are explicit about these ceilings throughout.

## Ch.2 — Where the data comes from (and where it lies)
The SBA publishes every 7(a) and 504 loan: amount, dates, sector, geography, lender, and a status
(paid-in-full, charged-off, still current). **Charge-off ≠ business closure** — it's a lender writing
off a guarantee, not proof the business died (Ch.7 tests how close those are). **Paid-in-full ≠
success** either — many pay off by refinancing or selling. The data also *lies* in specific ways we
had to fix: the status codes don't match SBA's own dictionary; and the "loan term" field is silently
updated when a loan is restructured in distress, so it leaks the outcome — a trap that makes a naive
default-prediction model look 96% accurate when the honest number is ~61%. And ignore round
"silver-tsunami" headline counts; the loan-level truth is messier and more useful.

## Ch.3 — How risky is it, really?
Of SBA 7(a) loans made FY2000–2015, about **14%** ultimately charge off (13.5% once you properly
account for loans still open). The bad news comes **early**: the median charge-off happens ~4 years
in, and you've largely learned your fate by year 8. So the first few years are when you find out.
One subtlety the survival math adds: a **long-term loan looks far safer year-to-year than it really is
over its whole life.** A 25-year loan has a very low charge-off rate in any single year, but it's
exposed for so long — and can't "graduate" early the way a short loan does by paying off — that its
*lifetime* odds of charging off are only modestly lower than a short loan's, not dramatically lower as
the annual rate suggests. Don't mistake a calm yearly number for a safe loan.

## Ch.4 — When you buy beats what you buy
The single biggest driver of whether your loan goes bad is **the year you bought** — the vintage. The
FY2007 cohort charged off at **31.6%**; calm-year cohorts, 5–7%. Vintage swamps industry by roughly
**12×**. Industry matters, but mostly as a **crisis amplifier**: in calm years sectors look similar;
in a downturn the spread between safe and risky sectors blows out 3–4×, with Real Estate, Construction,
and Finance hit hardest. And the restaurant myth is wrong — Accommodation & Food Services charges off
about *average*, not worst. The genuinely dangerous pockets were finance/real-estate intermediaries in
the boom. Bottom line for a buyer: **macro timing and the local economy you're buying into matter more
than the industry label** — and we can show the vintage effect is, mechanically, the realized local
house-price and unemployment path each cohort lived through. We tried hard to pin this down *causally*
— a natural experiment around the 2009 stimulus guarantee increase, a regression-discontinuity at a
loan-size threshold, a machine-learning causal estimator, and a shift-share instrument that uses
national industry trends to predict each state's local downturn — and every one either failed its own
validity test, collapsed back to the plain correlation, or came back too imprecise to call. That's the
honest ceiling: in this data the crisis and the local economy are so entangled that we can *bound* the
macro story but not prove it clean. Treat the patterns as strong associations, not laboratory-grade
cause and effect.

## Ch.5 — Frequency vs severity: what a default actually costs
Defaulting often isn't the same as losing a lot. **Retail** loses the most *per dollar* lent; **Real
Estate** defaults most *often* but loses little per dollar, because its failed loans are small and
partly collateralized (median charged-off $35K vs $75K paid-in-full). Of the dollars that are charged
off, the **taxpayer absorbs ~two-thirds via the guarantee, the lender ~one-third** — and note neither
of those is *your* equity, which the data never sees. Recoveries (30–50% generally, more on real
estate) mean charge-off overstates the true loss.

## Ch.6 — What return should you demand?
We build a transparent required-return model and benchmark it to public equity (~9%) and the
published search-fund range (~30–35%). Under normal conditions the modeled buyer return clears the
public-equity bar comfortably (~49%, but that's an **optimistic ceiling** — it ignores taxes, capex,
illiquidity, and assumes the purchase multiple). The important, sobering result: **condition that
return on the macro state and it falls to ~5% — below public equity — under a GFC-scale shock.** In
other words, the apparent premium is real in calm times and *compensation for downturn risk you bear
in bad times*, not free alpha. We can't settle "compensation vs alpha" without real equity returns —
but we can show the return is fragile exactly when the economy is.

## Ch.7 — Did the loan tell the truth? A multi-state reality check
Everything above assumes a charge-off means the business actually failed. We tested it three ways —
up close in Florida, again in Texas, and from 30,000 feet against Census business-death data. A Wisconsin
pilot (9 businesses) was suggestive but too small to trust. So we matched **24,000 recent Florida SBA
borrowers to the Florida business registry**: of the charged-off borrowers, **80% map to an inactive/
dissolved entity; of the paid-in-full borrowers, only 33% do** (odds ratio ~8, overwhelmingly
significant, and it holds *within every vintage*). **The loan record tracks the business.** Caveats a
careful buyer should keep: the registry only covers formal corporations/LLCs (not sole proprietors),
and "inactive" sometimes just means a missed annual filing — so it's a strong proxy, not literal proof
of closure. But the core assumption of this whole book now stands on real evidence, not faith.

We also checked it from 30,000 feet. Matching SBA charge-off rates to Census data on *actual* business
deaths across every state and year, the two move together — but mostly because both exploded in the
2008–2010 crisis. Strip the crisis out and the link is real but modest: in normal years, states where
more businesses were dying did see somewhat more SBA charge-offs, not dramatically more. And notably,
SBA borrowers' charge-offs spiked about three times in the crisis while the broad business-death rate
rose only about a sixth — these government-backed borrowers are far more sensitive to a downturn than
the average business. So the loan record tracks real failure both up close (Florida) and at the market
level, but the market-level link is honest and moderate, not a perfect mirror.

We also checked a second state. In Texas, charged-off companies are about four times less likely than
paid-off ones to still show up as active state-tax filers — the same direction as Florida, so the
"loan tells the truth" finding isn't a Florida quirk. But Texas only publishes *active* businesses (not
a clean dead/alive flag like Florida), and failed firms tend to be smaller and less likely to be on the
tax rolls even while alive — so that 4× is an upper bound on the real signal, weaker corroboration
rather than a clean replication.

## Ch.8 — Reading a deal
Turning the base rates into a checklist. **Weight macro timing and the local economy heavily** — you
are most exposed where and when house prices and employment can fall hard (a downturn roughly doubles
charge-off rates). **Treat industry as a downturn amplifier, not a verdict** — and don't over-fear
restaurants or over-trust real estate (it defaults often). **Demand a return that survives a bad
vintage**, because the premium is downturn compensation. **Mind the lender** — community/regional banks
show materially lower loss rates than the highest-volume national SBA shops. And know the limits: these
are SBA-underwritten borrowers (selected), the equity return is modeled not measured, and your specific
deal can always differ from the base rate. One last honesty note: we threw the modern causal-inference
toolkit at this data — natural experiments, machine learning, formal sensitivity bounds — and it mostly
confirmed that these are *strong associations*, not airtight cause-and-effect. The one confident-sounding
result that softened under scrutiny was the lender-skill story: the "Wisconsin lenders are better" edge
turns fragile once you account for *which* lenders happen to operate there. Trust the broad patterns;
stay humble about precise causal magnitudes.

## Appendix — Methods & reproducibility
Survival/competing-risks (Kaplan–Meier, Aalen–Johansen), discrete-time hazard (cloglog), the Fine–Gray
competing-risks subdistribution, random-survival-forest / gradient-boosted survival and time-varying-
covariate hazards, fixed-effects LPMs (lender-clustered), the ARRA-2009 difference-in-differences and
Double-ML causal attempts, the macro panel (FHFA HPI + FRED), the Florida entity match, the Census BDS
market benchmark, Oster / Cinelli–Hazlett sensitivity bounds, a multilevel lender frailty decomposition,
and a Census-CBP shift-share (Bartik) IV — all deterministic and re-runnable
(verify_determinism.sh). Every figure has a tiered FINDINGS entry with its strongest objection; **25 of
26 substantive results had an overclaim caught and corrected by an adversarial crosscheck** — a rate
that is itself a caution about how easily observational results in this domain are overstated. See
docs/METHODS.md.
The lender-skill question got a multilevel frailty model (roughly half-to-two-thirds of the cross-lender
charge-off gap is just *what* lenders lend on, with a real but bounded lender effect remaining), and the
local-economy question got a shift-share (Bartik) instrument — which, despite a strong first stage, came
back too imprecise to settle (its confidence interval spans both zero and the simple correlation). Four
separate attempts at airtight causal proof — a threshold experiment, the 2009 stimulus, machine learning,
and the shift-share instrument — all came up short, which is the honest headline: this data describes and
bounds, it does not prove cause.
