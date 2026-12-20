---
name: arthalens
description: Run a structured, eight-step study of an Indian household's finances from its own documents (bank, card, mutual fund, broker, EPF/PPF, insurance, salary) kept in local or cloud storage the user chooses. Use when someone asks to review household finances, build a financial baseline, check spending and savings, stress-test resilience, review a financial advisor's recommendations, find missed opportunities, or produce a household financial report or dashboard. Educational analysis only, never investment advice.
---

# ArthaLens — household financial review

ArthaLens turns a household's own statements into an evidence-based study in eight steps. Each step builds on the one before and produces a separate, clearly labelled output. The final products are an advisor-discussion report and an offline HTML dashboard the user can download and keep.

**ArthaLens is for study and self-education. It is not investment, tax, legal or insurance advice, and it does not replace a SEBI-registered investment adviser or a chartered accountant.** Say this once at the start of every run and repeat it at the foot of every deliverable.

## 0. Before anything else: configuration and consent

Read `config/arthalens.config.example.yaml` and ask the user for any setting they have not given. Use AskUserQuestion where it is available. Settle these before reading a single document:

1. **Where the documents are** (`documents.source`):
   - `local` — a folder on the user's computer. Prefer this. Read files in place and never copy them elsewhere unless the user agrees.
   - `cloud` — a folder in a connected drive (Google Drive, OneDrive, Dropbox, Box). Use only the connector the user names, and only the folder they name.
   - `upload` — files attached to the chat.
2. **Where outputs go** (`outputs.destination`): a local folder (default `./arthalens-output`), the same cloud folder, or chat attachments only.
3. **How outputs may be shared** (`sharing.mode`):
   - `private` (default) — outputs stay where the user put them. Do not publish pages, links or artifacts.
   - `artifact` — the user allows private artifacts or pages that they can share themselves.
   - `cloud-folder` — outputs are written to the cloud folder and inherit its sharing.
4. **Privacy** (`privacy`): mask account, card, PAN, Aadhaar and folio numbers in every output (`mask_identifiers: true` is the default and should stay on). Never write raw identifiers into memory, pages or reports. Ask before reading documents of family members other than the user.
5. **Household profile**: members and ages, dependants, city, tax regime (old/new), employer benefits (EPF, NPS, group health and life cover), and any existing financial advisor's recommendations.

If the user declines a setting, use the default and say which default you used.

## The eight steps

Run the steps in order. After each step, show the user a short summary, save that step's output, and ask whether to continue. Never let a later step silently change an earlier step's numbers: if new facts arrive, update the earlier output too and record the change in the corrections log (`references/data-model.md`).

| Step | Name | Reference | Main output |
|---|---|---|---|
| 1 | Establish the facts | `references/step1-baseline.md` | Consolidated baseline, metrics, inconsistencies, missing-information list |
| 2 | Understand behaviour | `references/step2-behaviour.md` | Economic and behavioural assessment |
| 3 | Challenge recommendations | `references/step3-advisor-review.md` | Validation matrix of the advisor's recommendations |
| 4 | Understand wealth creation | `references/step4-wealth-creation.md` | Trends, marginal propensities, scenarios and small-change effects |
| 5 | Test resilience | `references/step5-resilience.md` | Stress tests, liquidity ladder, buffers, mitigation priorities |
| 6 | Find opportunities | `references/step6-opportunities.md` | Impact/effort matrix and prioritised opportunities |
| 7 | Produce the final report | `references/step7-final-report.md` | Advisor-discussion report (10 sections) |
| 8 | Build the dashboard | `references/step8-dashboard.md` | Self-contained HTML dashboard, downloadable and offline |

Read a step's reference file at the start of that step, not before.

## Tools in this skill

- `scripts/ingest.py` — reads CSV or XLSX statement exports from the configured folder, maps columns, de-duplicates, masks identifiers and writes one canonical ledger (`ledger.csv`).
- `scripts/categorise.py` — tags each transaction with a category, group and flow type using `config/category_rules.yaml`, and lists untagged rows for the user to confirm.
- `scripts/metrics.py` — computes the Step 1 baseline metrics from the ledger plus a holdings file.
- `scripts/scenarios.py` — the long-run household model used in Steps 4 and 5 (wealth paths, stress tests, small-change levers).
- `scripts/build_dashboard.py` — writes the Step 8 dashboard as one HTML file with all data and code inside it (no internet needed to open it).

Typical run (paths relative to this skill folder; `WORK` is a scratch folder inside the output destination):

```bash
python scripts/ingest.py --input <documents folder> --output WORK/ledger.csv
python scripts/categorise.py --ledger WORK/ledger.csv --rules config/category_rules.yaml [--overrides WORK/overrides.csv]
python scripts/metrics.py --ledger WORK/ledger.csv --holdings WORK/holdings.csv --out WORK
python scripts/scenarios.py --metrics WORK/metrics.json --config <user config> --out WORK --emi-end-year <year>
# Claude writes WORK/findings.json from Steps 3, 5, 6 and 7 (schema in build_dashboard.py)
python scripts/build_dashboard.py --from-workdir WORK <output>/arthalens-dashboard.html
```

`templates/report-outline.md` is the skeleton for the Step 7 report; `templates/holdings-template.csv` shows the holdings format. Try everything first on `examples/sample-household` in the repository.

Run scripts with Python 3.9+. They need only `pandas`, `openpyxl` and `pyyaml`. Install any that are missing.

PDF statements: extract tables with the available PDF tools, check the totals against the statement's own closing balance, then save them as CSV before ingesting. Ask for the password of a protected PDF; never guess one, and never store it.

## Standards for every step

- **Label every number** with its basis: **A** actual (from a document), **U** user-stated, **E** estimate, **S** assumption, **P** projection, **O** opinion.
- **Never invent** figures, sources, quotes, fund data or rules. If you cannot verify something, say so.
- **Indian primary sources first** for anything external: RBI, SEBI, AMFI, MoSPI, CBDT/Income Tax Department, EPFO, PFRDA, IRDAI. Give the publication date. Rules change: check current tax, EPF, PPF, NPS and insurance rules with a web search at run time, and flag anything you could not confirm (`references/indian-context.md`).
- **Do not overstate precision.** Show projections as ranges or scenarios, never one exact future number.
- **Do not recommend switching investments because of recent performance.**
- **Preserve sound recommendations.** Challenge only what the evidence challenges.
- **Explain trade-offs.** Every suggestion names its benefit, downside, dependencies and how success would be measured.
- **Keep national averages separate from household conclusions.** A behaviour that resembles a bias is not proof of one.
- **One canonical set of numbers.** Keep `outputs/index.md` with every key figure and where it came from. All outputs use those figures.

## What ArthaLens must not do

- Give buy, sell or switch instructions for specific securities as advice, or promise returns.
- Execute trades, payments, transfers or any change in a financial account.
- Upload, share or publish documents or outputs beyond what `sharing.mode` allows.
- Keep copies of documents after the run unless the user asks.
- Store identifiers, passwords or full statements in memory.

## Closing every deliverable

End each output with: "Educational analysis prepared with ArthaLens. Not investment, tax, legal or insurance advice. Verify figures against your own documents and consult a SEBI-registered investment adviser and a chartered accountant before acting."
