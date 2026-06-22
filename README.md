# SMB Acquisition & Lower-Middle-Market Research Program

A long-horizon, verifiable research program on the economics of small-business acquisition —
survival, succession, transaction markets, and returns. Mission, rules, source stack, and
backlog live in **[`CLAUDE.md`](CLAUDE.md)** (the single source of truth). We optimize for
*true and durable*, not *fast and impressive*: every claim is evidence-tiered and cited or
flagged; every number is regenerable from a script.

## Layout
```
data/raw          # immutable external pulls (gitignored; regenerable via analysis/_ingest)
data/cards        # one card per dataset: source, retrieval date, sha256, schema, caveats
lit               # one annotated bibliography per literature body
analysis          # one folder per empirical question: scripts + outputs
FINDINGS.md       # append-only, dated, evidence-tiered findings ledger
OPEN_QUESTIONS.md # ranked live backlog
SESSION_LOG.md    # one line per session
```

## Reproduce
```bash
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python analysis/_ingest/download_sba.py        # pull SBA FOIA data + manifest
./.venv/bin/python analysis/chargeoff-by-naics/analyze_chargeoff.py
```
Raw bulk files are not committed; `data/raw/MANIFEST.json` (URLs + sha256 + row counts) and
the dataset cards make every pull verifiable and regenerable.

## Status
First session (2026-06-22): SBA 7(a)/504 FOIA ingested + first finding shipped (charge-off
rates by NAICS). See `FINDINGS.md` and `SESSION_LOG.md`.
