# ArthaLens optional tools

These Python scripts reproduce the method in `plugins/arthalens/skills/arthalens/references/computations.md` as ready-made code, for people who want to run ArthaLens locally (for example in Claude Code) or check its numbers.

They are kept outside the plugin folder on purpose: the skill works without them, and the Claude directory accepts only text, Markdown, JSON, YAML and images in a community plugin.

| Script | Does |
|---|---|
| `scripts/ingest.py` | Statement exports → masked, de-duplicated ledger |
| `scripts/categorise.py` | Tags the ledger with `category_rules.yaml` |
| `scripts/metrics.py` | Step 1 metrics, monthly table, spending mix |
| `scripts/scenarios.py` | Steps 4–5 scenario model |
| `scripts/build_dashboard.py` | Step 8 offline HTML dashboard |

Requirements: Python 3.9+ with pandas, openpyxl and pyyaml (install them with your usual package manager; see https://pip.pypa.io/).

Run each script with `--help` for its options. The main README shows a full run on the fictional sample household.
