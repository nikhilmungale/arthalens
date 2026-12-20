#!/usr/bin/env python3
"""ArthaLens ingest: turn bank and card statement exports into one canonical ledger.

Usage:
  python ingest.py --input <folder> --output <workdir>/ledger.csv [--owner self]

Reads every .csv / .xlsx / .xls file in <folder> (not sub-folders). File names may follow
<owner>__<account-label>.csv (for example "spouse__icici-card.csv"); otherwise the owner is
--owner and the account label is the file name.

Column names are detected automatically (Date / Txn Date / Value Date, Narration /
Description / Particulars, Debit / Withdrawal, Credit / Deposit, or one Amount column
with an optional Dr/Cr column). Identifiers such as account, card, PAN and Aadhaar numbers
are masked before anything is written. Nothing is sent anywhere.
"""
import argparse, hashlib, re, sys
from pathlib import Path
import pandas as pd

DATE_COLS = ["date", "txn date", "transaction date", "value date", "posting date", "tran date"]
NARR_COLS = ["narration", "description", "particulars", "remarks", "details", "transaction details", "merchant"]
DEBIT_COLS = ["debit", "withdrawal", "withdrawal amt", "withdrawal amount", "debit amount", "dr amount", "withdrawals"]
CREDIT_COLS = ["credit", "deposit", "deposit amt", "deposit amount", "credit amount", "cr amount", "deposits"]
AMOUNT_COLS = ["amount", "transaction amount", "amt", "amount (inr)", "amount(inr)"]
DRCR_COLS = ["dr/cr", "cr/dr", "type", "debit/credit", "txn type"]

PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
LONG_DIGITS = re.compile(r"(?<!\d)(\d[\d\s-]{6,}\d)(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
UPI = re.compile(r"\b[\w.-]+@[a-z]{2,}\b", re.I)


def mask(text: str) -> str:
    """Hide identifiers: keep only the last four digits of long numbers."""
    if not isinstance(text, str):
        return text
    text = PAN.sub("PAN••••", text)
    text = EMAIL.sub("[email]", text)
    text = UPI.sub("[upi-id]", text)

    def _m(m):
        digits = re.sub(r"\D", "", m.group(1))
        return "••" + digits[-4:] if len(digits) >= 8 else m.group(1)
    return LONG_DIGITS.sub(_m, text)


def find(cols, names):
    low = {c.lower().strip(): c for c in cols}
    for n in names:
        if n in low:
            return low[n]
    for n in names:
        for lc, c in low.items():
            if n in lc:
                return c
    return None


def read_any(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        import csv
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
            rows = list(csv.reader(fh))
        width = max((len(r) for r in rows), default=0)
        raw = pd.DataFrame([r + [""] * (width - len(r)) for r in rows], dtype=str)
    else:
        raw = pd.read_excel(path, header=None, dtype=str).fillna("")
    # Statements often start with a few lines of bank boilerplate: find the header row.
    for i in range(min(40, len(raw))):
        row = [str(x).strip().lower() for x in raw.iloc[i].tolist()]
        if any(any(k == c or k in c for c in row) for k in DATE_COLS) and any(any(k in c for c in row) for k in NARR_COLS):
            df = raw.iloc[i + 1:].copy()
            df.columns = [str(x).strip() for x in raw.iloc[i].tolist()]
            return df
    raise ValueError("no header row with a date and a description column")


def to_num(s):
    s = str(s).replace(",", "").replace("₹", "").replace("INR", "").strip()
    if s in ("", "-", "nan", "None"):
        return 0.0
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        v = float(s)
    except ValueError:
        return 0.0
    return -v if neg else v


def normalise(df: pd.DataFrame, path: Path, default_owner: str) -> pd.DataFrame:
    cols = list(df.columns)
    dcol, ncol = find(cols, DATE_COLS), find(cols, NARR_COLS)
    dr, cr, amt, drcr = find(cols, DEBIT_COLS), find(cols, CREDIT_COLS), find(cols, AMOUNT_COLS), find(cols, DRCR_COLS)
    if not dcol or not ncol or not ((dr and cr) or amt):
        raise ValueError(f"could not map columns {cols}")
    out = pd.DataFrame()
    out["date"] = pd.to_datetime(df[dcol], dayfirst=True, errors="coerce")
    out["narration"] = df[ncol].astype(str).map(mask)
    if dr and cr:
        out["amount"] = df[cr].map(to_num) - df[dr].map(to_num)
    else:
        a = df[amt].map(to_num)
        if drcr:
            sign = df[drcr].astype(str).str.lower().str.strip().map(lambda x: -1 if x.startswith("d") else 1)
            a = a.abs() * sign
        out["amount"] = a
    stem = path.stem
    owner, label = (stem.split("__", 1) + [""])[:2] if "__" in stem else (default_owner, stem)
    out["owner"] = owner
    out["account"] = mask(label or stem)
    out["source_file"] = path.name
    out = out.dropna(subset=["date"])
    out = out[out["amount"] != 0]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--owner", default="self")
    a = ap.parse_args()
    folder = Path(a.input).expanduser()
    frames, report = [], []
    for p in sorted(folder.iterdir()):
        if p.suffix.lower() not in (".csv", ".xlsx", ".xls") or p.name.startswith("~"):
            continue
        try:
            f = normalise(read_any(p), p, a.owner)
            frames.append(f)
            report.append(f"OK    {p.name}: {len(f)} rows, {f['date'].min():%Y-%m-%d} to {f['date'].max():%Y-%m-%d}")
        except Exception as e:  # keep going; the user is told which file failed
            report.append(f"SKIP  {p.name}: {e}")
    if not frames:
        print("\n".join(report)); sys.exit("No statement could be read.")
    led = pd.concat(frames, ignore_index=True).sort_values(["date", "account"])
    key = led["date"].dt.strftime("%Y-%m-%d") + "|" + led["owner"] + "|" + led["amount"].round(2).astype(str) + "|" + led["narration"].str[:40]
    # Number repeats within a file so genuine same-day, same-amount purchases survive, while the
    # same statement loaded twice (or overlapping exports) collapses to one copy.
    key = key + "#" + led.groupby([led["source_file"], key]).cumcount().astype(str)
    led["row_id"] = key.map(lambda k: hashlib.sha1(k.encode()).hexdigest()[:12])
    before = len(led)
    led = led.drop_duplicates("row_id")
    led["date"] = led["date"].dt.strftime("%Y-%m-%d")
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    led[["date", "account", "owner", "narration", "amount", "source_file", "row_id"]].to_csv(a.output, index=False)
    print("\n".join(report))
    print(f"Ledger: {len(led)} rows ({before - len(led)} duplicates removed) -> {a.output}")


if __name__ == "__main__":
    main()
