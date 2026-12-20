# Data model and record-keeping

## Canonical ledger (`ledger.csv`)
| column | meaning |
|---|---|
| date | ISO date (YYYY-MM-DD) |
| account | masked label, e.g. `HDFC-SB-••1234` |
| owner | self / spouse / … |
| narration | statement text (identifiers masked) |
| amount | signed INR: money in positive, money out negative |
| category, group, flow | from `config/category_rules.yaml` |
| source_file | file the row came from |
| row_id | stable hash used for de-duplication |

## Holdings (`holdings.csv`)
`asset, asset_class, owner, value, cost, as_of, source, liquidity_tier` where asset_class is one of `Indian equity`, `Foreign equity`, `Debt & deposits`, `Retirement (EPF/PPF/NPS)`, `Gold & alternatives`, `Cash`, `Property`, and liability rows carry a negative value with class `Loan`.

## Basis tags
A actual · U user-stated · E estimate · S assumption · P projection · O opinion.

## Canonical index (`outputs/index.md`)
One table of key figures (name, value, basis, source, step) and a corrections log (date, what changed, why, which outputs were updated). Every later output reads from here.
