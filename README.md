<img src="docs/icon.png" alt="ArthaLens logo" width="96" align="right">

# ArthaLens — free household finance review for Indian families (Claude skill)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude skill](https://img.shields.io/badge/Claude-skill-d0832b)](https://nikhilmungale.github.io/arthalens/)
[![Made for India](https://img.shields.io/badge/Made%20for-Indian%20households-2e7d4f)](#the-eight-steps)
[![Not financial advice](https://img.shields.io/badge/For%20study%20only-not%20advice-b3363f)](DISCLAIMER.md)

![ArthaLens — study your household finances in eight structured steps](docs/og-image.png)

**A study lens on your household's money.** *Artha* (अर्थ) means wealth and purpose. ArthaLens is an open-source skill for Claude. It reads an Indian household's own financial documents and walks it through an eight-step study. The study ends with an adviser-discussion report and a dashboard you can open offline.

> **For study only, not advice.** ArthaLens helps you understand your finances and prepare better questions for a SEBI-registered adviser. It does not tell you what to buy or sell. See [DISCLAIMER.md](DISCLAIMER.md).

**Project page:** https://nikhilmungale.github.io/arthalens/ · **Privacy:** [Privacy policy](https://nikhilmungale.github.io/arthalens/privacy.html) · **Terms:** [Terms of use](https://nikhilmungale.github.io/arthalens/terms.html) · **Support:** [GitHub Issues](https://github.com/nikhilmungale/arthalens/issues)

## The eight steps

| # | Step | You get |
|---|---|---|
| 1 | **Establish the facts.** Read the documents from local or cloud storage, then build and check a consolidated baseline | Household profile, metrics, inconsistencies, list of missing information |
| 2 | **Understand behaviour.** Find economic patterns and possible behavioural biases, each tested against the evidence | Assessment of economics and behaviour |
| 3 | **Challenge recommendations.** Assess your adviser's plan independently | Matrix of what to validate, refine or reassess, plus questions for the adviser |
| 4 | **Understand wealth creation.** See how income, spending and saving build wealth | Trends, scenarios, effect of small changes |
| 5 | **Test resilience.** Model job loss, inflation, medical and family shocks, and market falls | What breaks first, buffers, mitigation priorities |
| 6 | **Find opportunities** across the whole household structure | Impact/effort matrix and a list of what *not* to change |
| 7 | **Produce the final report.** Consolidate everything into a document for the adviser discussion | 10-section report with an action plan for each time horizon |
| 8 | **Build the dashboard** as one self-contained HTML file | A file to download, open offline and keep |

See a [sample dashboard](https://nikhilmungale.github.io/arthalens/sample-dashboard.html) built from a fictional household.

**Good for:** a personal finance health check, preparing for a meeting with your financial adviser, reviewing a mutual fund portfolio in the context of the whole household, sizing an emergency fund, checking EPF, PPF and NPS alongside other savings, and stress-testing a home loan against job loss or a medical emergency.

## Your documents stay where you choose

ArthaLens asks before reading anything. You choose:

- **Source:**
  - a local folder (recommended);
  - a cloud folder, reached through a connector you already use (Google Drive, OneDrive, Dropbox, Box);
  - files you attach in the chat.
- **Outputs:** a local folder, a cloud folder, or the chat only.
- **Sharing:**
  - `private` (the default): no links or published pages;
  - `artifact`;
  - `cloud-folder`.

ArthaLens masks identifiers such as account, card, PAN and Aadhaar numbers when it reads them in. Nothing is saved to Claude's memory, except non-sensitive preferences if you ask for that. To set all of this up front, copy [`config/arthalens.config.example.yaml`](plugins/arthalens/skills/arthalens/config/arthalens.config.example.yaml).

## Data handling

| What | Where it goes | How long |
|---|---|---|
| Your documents (statements, CAS, policies, salary slips) | **Read** from the location you choose: a local folder, a cloud folder through **your own** connector (Google Drive, OneDrive, Dropbox or Box), or files attached in the chat | Not copied or moved; left where they are |
| Working files (ledger, holdings, metrics, scenarios) | A scratch folder inside **your** output location | Deleted at the end of a run unless you ask to keep them |
| Final outputs (report, dashboard): these contain personal financial data, with account, card, PAN, Aadhaar and folio numbers masked | **Your** output location: a local folder, your cloud folder, or the chat | Kept until you delete them |
| Web searches used to check current tax and regulatory rules | The search tool in your Claude session | The search queries contain **no** personal data |
| Claude's memory | Not used for statements, balances, identifiers or passwords | — |

ArthaLens has no servers, accounts, analytics or telemetry of its own, and it declares no connectors. It uses only the storage connector you already have and name, and it sends nothing to any other service. Claude's processing of your conversation is governed by [Anthropic's privacy policy](https://www.anthropic.com/legal/privacy) and your Claude plan. See also the [privacy policy](https://nikhilmungale.github.io/arthalens/privacy.html).

## Install

**Claude Code (plugin marketplace)**

```
/plugin marketplace add nikhilmungale/arthalens
/plugin install arthalens@arthalens
```

**Claude apps (claude.ai, desktop):** download `arthalens.skill` from the [latest release](https://github.com/nikhilmungale/arthalens/releases). Then upload it as a custom skill in the app's settings, if your plan and organisation allow custom skills. Menu names vary, so check Anthropic's help centre.

**Manual:** copy `plugins/arthalens/skills/arthalens` into `~/.claude/skills/`.

Then say: *"Run ArthaLens on my documents in ~/Finance/2025-26."*

## Before you begin

1. Collect these documents:
   - 12 months of bank and card statements (CSV or XLSX exports work best);
   - your mutual fund CAS;
   - broker holdings;
   - EPF, PPF and NPS statements;
   - loan statements;
   - insurance policies;
   - salary slips and Form 16.
2. Put them in **one folder** you control. Remove passwords from PDFs yourself first: ArthaLens never asks for or accepts passwords.
3. Write down your goals, your dependants and any advice you want reviewed.
4. Decide where outputs go and whether anything may be shared.
5. Read the disclaimer. Plan to discuss conclusions with a SEBI-registered adviser.

## Try it on sample data

The skill itself is instructions only. It does every calculation by the method in [`references/computations.md`](plugins/arthalens/skills/arthalens/references/computations.md). For a local run, or to check its numbers, the same method is also available as optional Python tools in [`tools/`](tools/README.md):

```bash
pip install pandas openpyxl pyyaml
python examples/sample-household/make_sample.py
S=plugins/arthalens/skills/arthalens; T=tools/scripts
python $T/ingest.py --input examples/sample-household/statements --output work/ledger.csv
python $T/categorise.py --ledger work/ledger.csv --rules $S/config/category_rules.yaml
python $T/metrics.py --ledger work/ledger.csv --holdings examples/sample-household/holdings.csv --out work
python $T/scenarios.py --metrics work/metrics.json --config examples/sample-household/sample.config.yaml --out work --emi-end-year 2038
cp examples/sample-household/findings.json work/
python $T/build_dashboard.py --from-workdir work work/dashboard.html
```

## Repository layout

```
.claude-plugin/marketplace.json      Claude Code marketplace entry
plugins/arthalens/skills/arthalens/  the skill: SKILL.md, references/, config/, templates/ (text only)
tools/                               optional Python tools that implement the same method
examples/sample-household/           fictional data for testing
docs/                                GitHub Pages site
```

## FAQ

**Is this financial advice?** No. It is an educational study tool and not a SEBI-registered adviser. It does not recommend buying, selling or switching investments.

**Where do my documents go?** Where you choose. The default is a local folder with nothing shared.

**Is it free?** Yes, MIT-licensed. You need access to Claude to run it.

## Contributing

Issues and pull requests are welcome, especially for bank statement formats, category rules and corrections to Indian rules. Never include real personal data in an issue, test or pull request.

## Privacy

See the [Privacy policy](https://nikhilmungale.github.io/arthalens/privacy.html) and the [Data handling](#data-handling) section above.

## Licence

MIT. See [LICENSE](LICENSE).
