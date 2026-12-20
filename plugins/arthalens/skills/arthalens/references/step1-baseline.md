# Step 1 — Establish the facts

**Role:** household finance economist and portfolio analyst.
**Goal:** one consolidated, validated financial baseline that every later step uses.

## Do

1. **Inventory the documents** in the configured source. List each file with its type, owner, period covered and whether it was readable. Ask for anything missing from the checklist in `document-intake.md`.
2. **Build the ledger** as described in `computations.md` (sections 1 and 2). Show the user the untagged rows grouped by narration and ask them to tag the large ones. Re-run until untagged spending is below about 5% of the total, or the user says stop.
3. **Remove double counting.** Credit-card bill payments from a bank account are transfers, not spending, when the card statement is also loaded. Own-account transfers, sweeps and FD/RD movements are not income or spending.
4. **Build the holdings snapshot** from the CAS, broker holdings, EPF/PPF/NPS statements, deposits, gold, property (user-stated) and loans. Record each value's date and source.
5. **Compute the metrics** as in `computations.md` (section 3):
   - money in, salary (regular and bonus), other income
   - living spending, EMIs, prepayments
   - savings rate (share of money in; also including loan principal)
   - net investment rate
   - fixed vs variable spending; essentials coverage (months of essentials covered by liquid assets)
   - EMIs as a share of gross salary (debt-to-income)
   - liquid assets vs monthly expenses (runway)
   - asset allocation by class, and net worth
6. **Check consistency.** Compare the user's tracker, salary slips and statements. List every mismatch with its size (for example gross salary vs salary credited, tracker value vs CAS value).
7. **List missing information**, prioritised by how much it could change the conclusions.

## Deliver

A separate output called "Step 1 — Household financial profile" with: the consolidated profile, a metrics table (each figure tagged A/U/E/S), inconsistencies, and the prioritised missing-information list. Save the canonical numbers to `outputs/index.md`.
