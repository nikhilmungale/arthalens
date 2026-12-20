#!/usr/bin/env python3
"""Generate a fictional household ("the Sharma family") for trying ArthaLens.
Every name, number and account here is invented. Run: python make_sample.py"""
import random, csv
from datetime import date, timedelta
from pathlib import Path
random.seed(7)
out = Path(__file__).parent / "statements"; out.mkdir(exist_ok=True)
start = date(2025, 4, 1)
rows_bank, rows_card = [], []
def d(m, day): y = 2025 + (3 + m) // 12; mm = (3 + m) % 12 + 1; return date(y, mm, min(day, 28))
for m in range(12):
    rows_bank.append((d(m,1), "NEFT CR SALARY ACME SOFTWARE PVT LTD", 0, 285000))
    if m == 5: rows_bank.append((d(m,15), "NEFT CR ANNUAL BONUS ACME SOFTWARE", 0, 420000))
    rows_bank.append((d(m,5), "EMI HOME LOAN 0000123456789 SAMPLEBANK", 62000, 0))
    rows_bank.append((d(m,5), "EMI CAR LOAN VEHICLE FIN 9876543210", 18500, 0))
    rows_bank.append((d(m,6), "ACH SIP ZEN MF FLEXI CAP", 25000, 0))
    rows_bank.append((d(m,6), "ACH SIP ZEN MF NIFTY 50 INDEX", 15000, 0))
    rows_bank.append((d(m,7), "ACH SIP ORBIT MF MIDCAP", 10000, 0))
    rows_bank.append((d(m,8), "PPF DEPOSIT", 12500 if m % 3 == 0 else 0, 0))
    rows_bank.append((d(m,10), "UPI-SOCIETY MAINTENANCE", 6500, 0))
    rows_bank.append((d(m,11), "BESCOM ELECTRICITY BILL", random.randint(2800, 5200), 0))
    rows_bank.append((d(m,12), "AIRTEL BROADBAND", 1199, 0))
    rows_bank.append((d(m,14), "SCHOOL FEES GREENFIELD", 62000 if m in (0, 6) else 0, 0))
    rows_bank.append((d(m,15), "HOUSEHELP SALARY UPI", 9000, 0))
    rows_bank.append((d(m,20), "CREDIT CARD BILL PAYMENT", 0, 0))  # replaced below
    rows_bank.append((d(m,22), "TRANSFER TO PARENTS UPI", 15000, 0))
    rows_bank.append((d(m,25), "INT CREDIT SAVINGS", 0, random.randint(900, 1400)))
    if m == 9: rows_bank.append((d(m,18), "FAMILY HEALTH INSURANCE PREMIUM", 38000, 0))
    if m == 2: rows_bank.append((d(m,18), "TERM INSURANCE PREMIUM", 24000, 0))
    card_total = 0
    for _ in range(random.randint(18, 26)):
        merch, lo, hi = random.choice([("SWIGGY", 250, 900), ("ZOMATO", 300, 1100), ("BIGBASKET", 800, 4500),
            ("AMAZON", 400, 6000), ("UBER", 150, 700), ("HP PETROL", 1500, 3500), ("DMART", 1200, 5000),
            ("APOLLO PHARMACY", 200, 1800), ("BOOKMYSHOW", 400, 1600), ("MYNTRA", 900, 4500), ("NETFLIX", 649, 649)])
        amt = random.randint(lo, hi); card_total += amt
        rows_card.append((d(m, random.randint(1, 28)), f"{merch} BANGALORE", amt, 0))
    if m in (4, 10):
        amt = random.randint(55000, 95000); card_total += amt
        rows_card.append((d(m, 16), "MAKEMYTRIP FLIGHTS HOTELS", amt, 0))
    rows_bank[-1 if rows_bank[-1][1] == "CREDIT CARD BILL PAYMENT" else
              [i for i, r in enumerate(rows_bank) if r[1] == "CREDIT CARD BILL PAYMENT" and r[0] == d(m,20)][0]] = (d(m,20), "CREDIT CARD BILL PAYMENT", card_total, 0)
rows_bank = [r for r in rows_bank if r[2] or r[3]]
with open(out / "self__bank-savings.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Sample Bank statement — fictional"]); w.writerow([])
    w.writerow(["Txn Date", "Narration", "Withdrawal Amt", "Deposit Amt"])
    for r in sorted(rows_bank): w.writerow([r[0].strftime("%d/%m/%Y"), r[1], r[2] or "", r[3] or ""])
with open(out / "self__rewards-card.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Date", "Description", "Amount", "Dr/Cr"])
    for r in sorted(rows_card): w.writerow([r[0].strftime("%d-%m-%Y"), r[1], r[2], "Dr"])
holdings = [
 ("Zen Flexi Cap Fund - Direct Growth", "Indian equity", "self", 1450000, 1100000, "2026-03-31", "CAS", 2),
 ("Zen Nifty 50 Index Fund - Direct Growth", "Indian equity", "self", 820000, 690000, "2026-03-31", "CAS", 2),
 ("Orbit Midcap Fund - Direct Growth", "Indian equity", "self", 610000, 450000, "2026-03-31", "CAS", 2),
 ("Global Tech Fund of Fund - Direct", "Foreign equity", "self", 240000, 200000, "2026-03-31", "CAS", 2),
 ("Employee Provident Fund", "Retirement (EPF/PPF/NPS)", "self", 2150000, "", "2026-03-31", "EPF passbook", 3),
 ("Public Provident Fund", "Retirement (EPF/PPF/NPS)", "self", 980000, "", "2026-03-31", "Bank", 3),
 ("Fixed deposit", "Debt & deposits", "self", 300000, 300000, "2026-03-31", "Bank", 1),
 ("Savings account", "Cash", "self", 410000, "", "2026-03-31", "Bank", 0),
 ("Gold jewellery (user estimate)", "Gold & alternatives", "spouse", 600000, "", "2026-03-31", "User", 3),
 ("Apartment (user estimate)", "Property", "joint", 11000000, "", "2026-03-31", "User", 3),
 ("Home loan outstanding", "Loan", "self", -5400000, "", "2026-03-31", "Lender", 3),
 ("Car loan outstanding", "Loan", "self", -420000, "", "2026-03-31", "Lender", 3)]
with open(Path(__file__).parent / "holdings.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["asset","asset_class","owner","value","cost","as_of","source","liquidity_tier"]); w.writerows(holdings)
print("Sample written to", out)
