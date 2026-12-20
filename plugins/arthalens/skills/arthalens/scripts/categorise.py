#!/usr/bin/env python3
"""ArthaLens categorise: tag every ledger row with category, group and flow.

Usage:
  python categorise.py --ledger <workdir>/ledger.csv --rules ../config/category_rules.yaml [--overrides overrides.csv]

overrides.csv (optional) has columns `match,category,group,flow` and is checked before the
rules file, so the user's own tags always win. The ledger is rewritten in place and the
largest untagged narrations are listed so the user can tag them.
"""
import argparse
from pathlib import Path
import pandas as pd
import yaml


def load_rules(rules_path, overrides):
    cfg = yaml.safe_load(Path(rules_path).read_text())
    rules = []
    if overrides and Path(overrides).exists():
        for _, r in pd.read_csv(overrides, dtype=str).fillna("").iterrows():
            rules.append({"match": [r["match"].lower()], "category": r["category"], "group": r["group"], "flow": r["flow"]})
    for r in cfg["rules"]:
        rules.append({**r, "match": [m.lower() for m in r["match"]]})
    return rules, cfg["default"]


def tag(narr, amount, rules, default):
    n = str(narr).lower()
    for r in rules:
        if not any(m in n for m in r["match"]):
            continue
        f = r["flow"]
        if f in ("income", "refund", "invest_in") and amount <= 0:
            continue
        if f in ("debt", "invest_out") and amount >= 0:
            continue
        if f == "spend" and amount > 0:
            return r["category"], r["group"], "refund"
        return r["category"], r["group"], f
    if amount > 0:
        return "Other money in", "Income", "income"
    return default["category"], default["group"], default["flow"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--rules", required=True)
    ap.add_argument("--overrides")
    a = ap.parse_args()
    led = pd.read_csv(a.ledger)
    rules, default = load_rules(a.rules, a.overrides)
    tags = [tag(n, amt, rules, default) for n, amt in zip(led["narration"], led["amount"])]
    led["category"], led["group"], led["flow"] = zip(*tags)
    led.to_csv(a.ledger, index=False)
    spend = led[led["flow"] == "spend"]
    unt = spend[spend["category"] == "Untagged"]
    share = abs(unt["amount"].sum()) / max(1, abs(spend["amount"].sum()))
    print(f"Tagged {len(led)} rows. Untagged spending: {share:.1%} of spending.")
    if len(unt):
        top = unt.assign(key=unt["narration"].str[:35]).groupby("key")["amount"].sum().sort_values().head(15)
        print("Largest untagged narrations (add them to overrides.csv):")
        for k, v in top.items():
            print(f"  {v:>12,.0f}  {k}")


if __name__ == "__main__":
    main()
