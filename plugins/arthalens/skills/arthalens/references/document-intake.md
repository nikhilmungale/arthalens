# Document intake checklist

| Document | Typical source | Used in |
|---|---|---|
| Savings / current account statements (12 months, CSV/XLSX preferred) | Net banking export | 1, 2, 4 |
| Credit card statements | Card portal | 1, 2, 4 |
| Mutual fund CAS (detailed, with transactions) | CAMS / KFintech / MF Central | 1, 3, 6 |
| Broker holdings and tax P&L | Zerodha Console, Groww, etc. | 1, 6 |
| EPF passbook, PPF and NPS statements | EPFO portal, bank, CRA | 1, 5, 6 |
| FD / RD advice and maturity schedule | Bank | 1, 5 |
| Salary slips, Form 16, AIS/26AS | Employer, Income Tax portal | 1, 6 |
| Insurance policies: term, health, top-up, group cover | Insurer, employer | 5, 7 |
| Loan statements and interest certificates | Lender | 1, 5, 6 |
| Employer stock / RSU statements | Broker | 1, 5, 6 |
| Property values, gold (user-stated) | User | 1 |
| Advisor's recommendations | Advisor deck or notes | 3 |

**Tips**
- Prefer CSV/XLSX exports. For PDFs, extract tables and reconcile to the closing balance before use.
- Statements are often password-protected. Ask the user to save an unlocked copy themselves. Never ask for or accept a password.
- Mask identifiers on ingest. Never write full account, card, PAN, Aadhaar or folio numbers into any output.
