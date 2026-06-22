# PAPER — working-paper outline (compiled from FINDINGS + /analysis)

> Academic-style working paper on the wedge (see `../THESIS.md`). Sections are
> *rendered from* the knowledge base; every number traces to a script in `/analysis`
> and a tiered entry in `../FINDINGS.md`. Status tags: [ ] todo, [~] drafting, [x] done.

**Working title:** *The Risk and Required Return of SBA-Financed Micro-Acquisitions:
Evidence from 1.9M Loans and a Wisconsin Validation.*

1. **Introduction** [ ] — the gap (firm-dynamics vs ETA-returns), the wedge, claims C1–C5.
2. **Data** [~] — SBA 7(a)/504 FOIA; coverage; the status-taxonomy / dictionary mismatch;
   event-time construction; censoring; selection caveats. (Card: `data/cards/sba-7a-504-foia.md`.)
3. **Survival of the loan** [ ] — KM, competing risks (PIF vs CHGOFF), discrete-time hazard,
   Cox; vintage dominance; sector & structure effects net of vintage. (Phase 1.)
4. **Loss and lender economics** [ ] — LGD, dollar-weighted loss, guarantee-net loss. (Phase 2.)
5. **The required-return model** [ ] — assumption-driven buyer return; PME & size-premium
   benchmark; sensitivity. Explicitly a model, not an IRR estimate. (Phase 2.)
6. **Does the loan track the business? A Wisconsin validation** [ ] — entity resolution;
   charge-off↔dissolution, PIF↔active; measurement-error implications. (Phase 3 — identification core.)
7. **Causal cuts** [ ] — RDD on guarantee thresholds; DiD around GFC/COVID/fee changes. (Phase 4.)
8. **Robustness** [ ] — censored vs resolved-only; clustering; thin cells; placebos.
9. **Discussion & limits** [ ] — the honest ceilings from THESIS.
10. **References** [ ] — verified citations (see `../lit/` and `../docs/METHODS.md`).

### Results already in the knowledge base (to fold in)
- Charge-off by NAICS: overall 14.4% (FY2000–15), ~2.3× sector spread, restaurants average.
- Vintage dominates industry ~12× (eta²); ranking stable only in GFC vintages.
- Frequency ≠ severity: Retail worst per dollar; Real Estate high-frequency/low-$-loss.
