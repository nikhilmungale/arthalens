#!/usr/bin/env python3
"""ArthaLens scenarios: the long-run household model for Steps 4 and 5.

Usage:
  python scenarios.py --metrics <workdir>/metrics.json --config arthalens.config.yaml --out <workdir>
         [--age 43] [--targets 55,60] [--emi-end-year 2041] [--start-year 2027]

A simple annual model: each year income and spending grow, EMIs are paid until they end,
the surplus is invested at the assumed return, and wealth is shown in today's money.
It is an illustration for comparing choices, not a forecast. Every input is written to the
output so it can be checked.
"""
import argparse, json
from pathlib import Path
import yaml


def run(p, years, *, gy=None, gc=None, r=None, loss_months=0, bare_budget=None, shock=0.0,
        stag_years=0, extra_save=0.0, raise_save=0.0, crash=0.0, crash_recovery=0, pay_cut=0.0, infl_shock=0.0):
    gy = p["pay_growth"] if gy is None else gy
    gc = p["spend_growth"] if gc is None else gc
    r = p["nominal_return"] if r is None else r
    Y, C, w = p["income"], p["spending"], p["investments"]
    eq = p["equity_share"]
    path = []
    for t in range(1, years + 1):
        if t > 1:
            g = 0.0 if t <= stag_years + 1 else gy
            prevY = Y
            dY = Y * g
            Y += dY
            if raise_save:
                # spending keeps pace with inflation; only (1 - raise_save) of the real raise is spent
                real_raise = max(0.0, dY - prevY * p["inflation"])
                C = C * (1 + p["inflation"]) + (1 - raise_save) * real_raise
            else:
                C = C * (1 + gc)
        Yt = Y * (1 - pay_cut) if t > 1 else Y
        Ct = C * (1 + infl_shock) if t == 1 else C
        emi = p["emi"] if p["start_year"] + t - 1 <= p["emi_end_year"] else 0.0
        lm = min(12, max(0, loss_months - 12 * (t - 1)))
        income = Yt * (12 - lm) / 12
        spend = Ct * (12 - lm) / 12 + (bare_budget or 0) * lm
        emi_t = emi if not lm else emi * (12 - lm) / 12
        s = income - spend - emi_t - (shock if t == 1 else 0) + extra_save * Yt
        rt = r
        if crash and t == 1:
            rt = -crash * eq + r * (1 - eq)
        elif crash and 1 < t <= 1 + crash_recovery:
            rt = ((1 + r) ** (crash_recovery + 1) / (1 - crash * eq + r * (1 - eq))) ** (1 / crash_recovery) - 1
        w = w * (1 + rt) + s * (1 + rt / 2)
        path.append(w / (1 + p["inflation"]) ** t)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metrics", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--age", type=int)
    ap.add_argument("--targets", default="55,60")
    ap.add_argument("--emi-end-year", type=int, default=2040)
    ap.add_argument("--start-year", type=int, default=2027)
    ap.add_argument("--equity-share", type=float, help="equity share of investments; default from metrics allocation")
    a = ap.parse_args()
    M = json.loads(Path(a.metrics).read_text())
    cfg = yaml.safe_load(Path(a.config).read_text())
    asm = cfg.get("assumptions", {})
    alloc = M.get("allocation", {})
    eq = a.equity_share if a.equity_share is not None else (
        sum(v for k, v in alloc.items() if "equity" in k.lower()) / max(1, sum(alloc.values())))
    p = dict(income=M["money_in"]["value"], spending=M["spending"]["value"], investments=M["investments"]["value"],
             emi=M["emis"]["value"], emi_end_year=a.emi_end_year, start_year=a.start_year, equity_share=eq,
             nominal_return=asm.get("nominal_return", 0.10), inflation=asm.get("inflation", 0.055),
             pay_growth=asm.get("pay_growth", 0.07), spend_growth=asm.get("spend_growth", 0.07))
    age = a.age or (cfg.get("household", {}).get("members", [{}])[0].get("age"))
    targets = [int(x) for x in a.targets.split(",")]
    years = max(targets) - age if age else asm.get("model_years", 17)
    idx = {t: (t - age - 1) if age else None for t in targets}
    bare = (M["spend_month"]["value"] * 0.6)  # assumption: essentials ~60% of living spending if income stops
    lump = M["money_in"]["value"] * 0.2

    S = {
        "Base case": {},
        "Income stops 6 months": dict(loss_months=6, bare_budget=bare),
        "Income stops 12 months": dict(loss_months=12, bare_budget=bare),
        "Income stops 18 months": dict(loss_months=18, bare_budget=bare),
        "Pay flat for 5 years": dict(stag_years=5),
        "Spending grows 3 points faster": dict(gc=p["spend_growth"] + 0.03),
        "Family expense (20% of a year's income)": dict(shock=lump),
        "Equity falls 35% in year 1, normal returns after": dict(crash=0.35),
        "Equity −35%, 3-year recovery (SIPs buy low)": dict(crash=0.35, crash_recovery=3),
        "Returns 2 points lower": dict(r=p["nominal_return"] - 0.02),
        "Returns 3 points lower": dict(r=p["nominal_return"] - 0.03),
        "Combined shock": dict(loss_months=12, bare_budget=bare, infl_shock=0.15, crash=0.35, shock=lump / 2, pay_cut=0.10),
    }
    L = {
        "Save 2% more of income": dict(extra_save=0.02),
        "Save 5% more of income": dict(extra_save=0.05),
        "Save 75% of each raise": dict(raise_save=0.75),
        "Return 1 point higher": dict(r=p["nominal_return"] + 0.01),
    }
    base = run(p, years)
    rows = []
    for name, kw in {**S, **L}.items():
        path = run(p, years, **kw)
        row = {"scenario": name, "kind": "lever" if name in L else ("base" if name == "Base case" else "stress")}
        for t, i in idx.items():
            if i is not None and 0 <= i < len(path):
                row[f"wealth_{t}"] = round(path[i])
        row["wealth_end"] = round(path[-1])
        row["change_end"] = round(path[-1] - base[-1])
        rows.append(row)
    res = {"assumptions": {**{k: v for k, v in p.items()}, "bare_budget_month": round(bare), "family_expense": round(lump),
                           "years": years, "age": age, "targets": targets, "basis": "S/P — illustrative model, not a forecast"},
           "rows": rows}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "scenarios.json").write_text(json.dumps(res, indent=1))
    for r_ in rows:
        print(f"{r_['scenario']:<42} end {r_['wealth_end']/1e7:6.2f} Cr  change {r_['change_end']/1e7:+6.2f} Cr")


if __name__ == "__main__":
    main()
