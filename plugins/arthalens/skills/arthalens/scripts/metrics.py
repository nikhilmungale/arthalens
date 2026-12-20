#!/usr/bin/env python3
"""ArthaLens metrics: the Step 1 baseline from the ledger and a holdings file.

Usage:
  python metrics.py --ledger ledger.csv --holdings holdings.csv --out <workdir> [--principal-share 0.5]

holdings.csv columns: asset, asset_class, owner, value, cost, as_of, source, liquidity_tier
  asset_class: Indian equity | Foreign equity | Debt & deposits | Retirement (EPF/PPF/NPS) |
               Gold & alternatives | Cash | Property | Loan (value negative)
  liquidity_tier: 0 same day, 1 within 3 days, 2 market-priced, 3 locked or conditional

Writes metrics.json (every figure with its basis tag), monthly.csv and spend_mix.csv.
"""
import argparse, json
from pathlib import Path
import pandas as pd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--holdings", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--principal-share", type=float, default=0.5,
                    help="share of EMIs that repays principal (estimate; use the loan statement if you have it)")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    led = pd.read_csv(a.ledger, parse_dates=["date"])
    led["month"] = led["date"].dt.to_period("M").astype(str)
    months = led["month"].nunique()
    f = lambda flow: led.loc[led["flow"].isin(flow if isinstance(flow, list) else [flow]), "amount"].sum()

    money_in = f(["income", "refund"])
    salary = led.loc[led["category"].isin(["Salary", "Bonus"]), "amount"].sum()
    bonus = led.loc[led["category"] == "Bonus", "amount"].sum()
    spending = -f("spend")
    emis = -f("debt")
    inv_out, inv_in = -f("invest_out"), f("invest_in")
    net_inv = inv_out - inv_in
    savings = money_in - spending - emis
    principal = emis * a.principal_share
    essentials_m = -led.loc[(led["flow"] == "spend") & (led["group"] == "Essentials"), "amount"].sum() / months
    fixed_groups = ["Essentials"]
    fixed_share = -led.loc[(led["flow"] == "spend") & led["group"].isin(fixed_groups), "amount"].sum() / max(spending, 1)

    h = pd.read_csv(a.holdings)
    h["value"] = pd.to_numeric(h["value"], errors="coerce").fillna(0)
    fin = h[~h["asset_class"].isin(["Property", "Loan"])]["value"].sum()
    prop = h[h["asset_class"] == "Property"]["value"].sum()
    loans = -h[h["asset_class"] == "Loan"]["value"].sum()
    liquid = h[(h["liquidity_tier"] <= 1) & (h["value"] > 0) & ~h["asset_class"].isin(["Property"])]["value"].sum()
    monthly_core = essentials_m + emis / months
    alloc = (h[~h["asset_class"].isin(["Property", "Loan"])].groupby("asset_class")["value"].sum()
             .sort_values(ascending=False))

    m = lambda label, value, unit, basis: {"label": label, "value": round(float(value), 4 if unit == "share" else 0), "unit": unit, "basis": basis}
    metrics = {
        "period": {"start": str(led["date"].min().date()), "end": str(led["date"].max().date()), "months": int(months)},
        "money_in": m("Money in", money_in, "INR", "A"),
        "salary": m("Salary incl. bonus", salary, "INR", "A"),
        "bonus": m("Bonus", bonus, "INR", "A"),
        "spending": m("Living spending", spending, "INR", "A"),
        "spend_month": m("Living spending a month", spending / months, "INR", "A"),
        "emis": m("Loan EMIs", emis, "INR", "A"),
        "emi_month": m("EMIs a month", emis / months, "INR", "A"),
        "savings_rate": m("Savings rate (share of money in)", savings / max(money_in, 1), "share", "A"),
        "savings_rate_principal": m("Savings rate incl. loan principal", (savings + principal) / max(money_in, 1), "share", "E"),
        "investment_rate": m("Net investment rate", net_inv / max(money_in, 1), "share", "A"),
        "fixed_share": m("Essentials share of spending", fixed_share, "share", "A"),
        "debt_to_income": m("EMIs as share of salary", emis / max(salary, 1), "share", "A"),
        "investments": m("Financial investments", fin, "INR", "A/U"),
        "property": m("Property", prop, "INR", "U"),
        "loans": m("Loans outstanding", loans, "INR", "A/U"),
        "net_worth": m("Net worth", fin + prop - loans, "INR", "A/U"),
        "liquid": m("Cash and deposits within 3 days", liquid, "INR", "A"),
        "runway_months": m("Months of essentials + EMIs covered", liquid / max(monthly_core, 1), "months", "E"),
        "allocation": {k: round(float(v)) for k, v in alloc.items()},
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1))

    mon = led.groupby("month").apply(lambda g: pd.Series({
        "money_in": g.loc[g["flow"].isin(["income", "refund"]), "amount"].sum(),
        "spending": -g.loc[g["flow"] == "spend", "amount"].sum(),
        "loan_payments": -g.loc[g["flow"] == "debt", "amount"].sum(),
        "invested": -g.loc[g["flow"] == "invest_out", "amount"].sum() - g.loc[g["flow"] == "invest_in", "amount"].sum(),
    })).reset_index().round(0)
    mon.to_csv(out / "monthly.csv", index=False)
    mix = (-led[led["flow"] == "spend"].groupby(["group", "category"])["amount"].sum()).reset_index().round(0)
    mix.columns = ["group", "category", "amount"]
    mix.sort_values("amount", ascending=False).to_csv(out / "spend_mix.csv", index=False)
    print(json.dumps({k: v["value"] for k, v in metrics.items() if isinstance(v, dict) and "value" in v}, indent=1))


if __name__ == "__main__":
    main()
