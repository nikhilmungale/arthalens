# Computation method

This is the single method for every number ArthaLens produces. Do each calculation in code with whatever the session offers, such as a data tool, a spreadsheet or a notebook. Keep intermediate files in a scratch folder inside the output destination. Write each result with its basis tag (see `data-model.md`).

## 1. Build the ledger

**Read each statement export** (CSV, XLSX or XLS) in the configured documents folder.
- Statements often begin with lines of bank boilerplate. The header row is the first of the first 40 rows that contains both a date column and a description column.
- Read CSV files row by row, so that short boilerplate lines do not hide the wider table.

**Map the columns** by name, case-insensitively, exact match first and then partial match:

| Field | Column names to look for |
|---|---|
| date | date, txn date, transaction date, value date, posting date, tran date |
| description | narration, description, particulars, remarks, details, transaction details, merchant |
| debit | debit, withdrawal, withdrawal amt, withdrawal amount, debit amount, dr amount, withdrawals |
| credit | credit, deposit, deposit amt, deposit amount, credit amount, cr amount, deposits |
| single amount | amount, transaction amount, amt, amount (inr) |
| sign column | dr/cr, cr/dr, type, debit/credit, txn type |

**Work out each amount.** Every amount is signed: money in is positive, money out is negative.
- With separate debit and credit columns, amount = credit − debit.
- With one amount column and a sign column, a value starting with "d" means debit.
- Remove commas, ₹ and "INR" before converting to a number. Treat brackets as negative.

**Read dates day-first** (Indian format). Drop rows whose date or amount cannot be read, and drop rows where the amount is zero.

**Assign owner and account.** A file named `<owner>__<account-label>.csv` gives both. Otherwise the owner is `self` and the account label is the file name.

**Mask identifiers** in descriptions and account labels before anything is written:
- PAN-shaped codes (five letters, four digits, one letter) become `PAN••••`.
- Email addresses become `[email]` and UPI IDs become `[upi-id]`.
- Any run of 8 or more digits, spaces or hyphens allowed, becomes `••` plus its last four digits.

**Remove duplicates.**
- Build a key from date | owner | amount rounded to 2 decimals | first 40 characters of the description.
- Inside one file, number repeats of the same key (#0, #1, …). This keeps genuine same-day, same-amount purchases.
- Across files, keep only one row per numbered key. This collapses overlapping exports and a statement that was loaded twice.

**Report to the user, for each file:** whether it was read or skipped (and why), how many rows it gave, the date range, and how many duplicates were removed.

PDF statements: extract the tables, check them against the statement's closing balance, and then treat them like a CSV.

## 2. Tag the transactions

Use `config/category_rules.yaml`. Each rule has match strings, a category, a group and a flow.

1. **User overrides come first.** These are tags the user has confirmed in this run, kept in an overrides table with the columns match, category, group and flow.
2. **The first matching rule wins.** A rule matches when any of its match strings appears in the lower-cased description.
3. **Sign rules:**
   - Rules with flow `income`, `refund` or `invest_in` only match credits.
   - Rules with flow `debt` or `invest_out` only match debits.
   - A `spend` rule that matches a credit is recorded with flow `refund`.
4. **When nothing matches:** a credit becomes "Other money in" (group Income, flow income), and a debit becomes the default (Untagged / Other / spend).
5. **Ask about untagged spending.** Work out untagged spending as a share of all `spend` rows. Show the user the 15 largest untagged descriptions, grouped by their first 35 characters, and ask for tags. Repeat until untagged spending is below about 5%, or until the user says stop.

**Double counting.** When card statements are loaded, a card-bill payment from the bank is flow `transfer`, not spending.

## 3. Step 1 metrics

Use `months` = the number of distinct calendar months in the ledger.

| Metric | Formula | Basis |
|---|---|---|
| Money in | sum of income + refund flows | A |
| Salary incl. bonus | sum of categories Salary and Bonus | A |
| Living spending | −(sum of spend flows) | A |
| EMIs | −(sum of debt flows) | A |
| Net investment | −(invest_out) − invest_in | A |
| Savings rate | (money in − spending − EMIs) / money in | A |
| Savings rate incl. loan principal | (savings + EMIs × principal share) / money in. Principal share comes from loan statements; otherwise 0.5, labelled as an estimate | E |
| Net investment rate | net investment / money in | A |
| Essentials share | Essentials-group spending / living spending | A |
| EMIs as share of salary | EMIs / salary | A |
| Financial investments | holdings excluding Property and Loan | A/U |
| Net worth | financial investments + property − loans | A/U |
| Liquid assets | positive holdings in liquidity tiers 0–1, excluding property | A |
| Runway (months) | liquid assets / (Essentials spending per month + EMIs per month) | E |
| Allocation | financial holdings summed by asset class | A |

Also produce these tables:
- **Monthly:** money in, spending, loan payments and net invested for each month.
- **Spending mix:** spending by group and category, largest first.

## 4. Long-run scenario model (Steps 4 and 5)

This is a yearly model for comparing choices. It is not a forecast. Show every input next to the results.

**Inputs:**
- Y₀ = money in, C₀ = living spending, W₀ = financial investments, E = EMIs per year (from the metrics).
- The year the EMIs end.
- From the config: return r, inflation i, pay growth g, spending growth s, and the horizon in years.
- Equity share q = equity holdings / financial holdings.

**For each year t = 1…T:**
- From year 2 on, pay grows: Y ← Y × (1 + g), except during a pay-freeze period. Spending grows: C ← C × (1 + s).
- EMI_t = E while the loan runs, and 0 after it ends.
- Surplus S_t = Y − C − EMI_t, less any one-off shock in year 1, plus any extra saving (a share of Y).
- Wealth W ← W × (1 + r_t) + S_t × (1 + r_t / 2). The surplus is assumed to arrive mid-year.
- Report W in today's money as W / (1 + i)^t.

**Scenarios to run** (state the values used):
- **Base case.**
- **Income stops for 6, 12 or 18 months.** During those months, income is zero and spending falls to a bare budget, by default 60% of living spending (an assumption). EMIs continue.
- **Pay flat for 5 years.**
- **Spending grows 3 points faster.**
- **Family expense** equal to 20% of a year's income, in year 1.
- **Equity falls 35% in year 1.** In that year r₁ = −0.35 × q + r × (1 − q), with normal returns afterwards. A variant lets markets recover over 3 years. In that variant, say plainly that SIPs bought during the fall make it look favourable.
- **Returns 2 or 3 points lower.**
- **Combined shock:** a 12-month income gap, 15% higher costs in year 1, a 35% equity fall, half the family expense, and pay 10% lower afterwards.

**Small levers:**
- save 2% or 5% more of income;
- save 75% of each raise (spending then grows only with inflation, plus 25% of the real part of each raise);
- returns 1 point higher.

**Output:** end-of-horizon wealth for each scenario, wealth at the user's target ages, and the change versus the base case. Present the results as ranges and comparisons, never as one exact future number.

## 5. Dashboard specification (Step 8)

Build **one HTML file**:
- All data is embedded as a JSON block. All styling and script are inline.
- Charts are drawn with plain SVG.
- No fonts, libraries, analytics or requests from the internet, so it opens offline and sends nothing anywhere.
- Support light and dark mode, and include print styles.

Use these sections, in this order. Leave out any section that has no data.

1. **Header:** household label (masked), period, as-of date, and a banner reading "For study only — not financial advice", with the key to basis tags.
2. **Headline figures:** tiles for savings rate, net investment rate, living spending per month, EMIs as share of salary, liquidity runway and net worth. Each tile shows its basis tag and, where judged, a status: good, watch or risk. Show the status with an icon and a word, never colour alone.
3. **Money in vs money out by month:** money in as one bar; spending and loan payments stacked beside it; a tooltip on hover; and a table view.
4. **Where the money went:** horizontal bars for the top 12 categories, coloured by group, with a legend and a table view.
5. **Asset allocation:** one stacked bar with percentages, and a list of the top holdings.
6. **Advisor recommendations:** a table with the recommendation, a verdict badge (VALIDATE / REFINE / REASSESS / INSUFFICIENT DATA) and the main reason.
7. **Financial health scorecard:** area, status and finding.
8. **Stress tests and levers:** bars showing the change from the base case, with losses to the left and gains to the right; the base-case value stated; and a table view.
9. **Opportunities:** a four-box grid of impact against effort.
10. **Action plan:** one column per horizon (0–3 months, 3–12 months, 1–3 years, 3–10 years). Each action shows why it matters and how success is measured.
11. **Footer:** the disclaimer and any sources.

Format rupees in Indian style: ₹ L for lakh and ₹ Cr for crore. Use thin bars with rounded ends and recessive gridlines. Give each colour one fixed meaning throughout. Before handing the file over, check that the headline figures match `outputs/index.md`.
