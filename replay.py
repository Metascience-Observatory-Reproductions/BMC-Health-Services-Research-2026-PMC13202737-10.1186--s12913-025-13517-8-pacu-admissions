"""Regenerate Table 10 of the paper (Actual Admissions, Forecast Admissions, Absolute Error;
28 days, 2021-12-06 to 2022-01-02) from NumPy's legacy seeded generator and compare every cell.

Recipe (one stream, seed 42, drawn in order):
    actual   = int(Normal(50, 15))   # 28 draws, stream positions 0-27, printed as floor()
    noise    = int(Normal(0, 5))     # 28 draws, stream positions 28-55, truncated toward zero
    forecast = actual + noise
    error    = abs(actual - forecast)

Writes compare.csv; exits non-zero unless every cell is reproduced exactly.
NumPy only; does not import rngdetect.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PUBLISHED = HERE / "BMC-Health-Services-Research-2026-PMC13202737-10.1186--s12913-025-13517-8-pacu-admissions.csv"

rows = list(csv.DictReader(open(PUBLISHED, encoding="utf-8")))
days = [r for r in rows if r["Date"] not in ("Mean", "SD")]
assert len(days) == 28

rs = np.random.RandomState(42)
actual_raw = rs.normal(50, 15, 28)            # stream positions 0-27 (unrounded)
noise_raw = rs.normal(0, 5, 28)               # stream positions 28-55 (unrounded)
actual = np.floor(actual_raw)                 # the printed integer count
noise = np.trunc(noise_raw)                   # integer noise, truncated toward zero
forecast = actual + noise
error = np.abs(actual - forecast)

# (column, generated exact value, printed value must equal this integer)
cols = [
    ("Actual Admissions", actual_raw, actual),
    ("Forecast Admissions", forecast, forecast),
    ("Absolute Error", error, error),
]


def fmt(d):
    return "0" if d == 0 else f"{d:.2e}"


out, ok, n = [], 0, 0
for i, r in enumerate(days):
    rec = {"row": i + 1, "Date": r["Date"]}
    for name, gen, as_printed in cols:
        pub = float(r[name])
        g = float(gen[i])
        rec[f"{name}_published"] = r[name]
        rec[f"{name}_generated"] = repr(g)
        rec[f"{name}_diff"] = fmt(pub - g)
        n += 1
        ok += pub == float(as_printed[i])
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

per_col = {name: sum(float(r[name]) == float(ap[i]) for i, r in enumerate(days)) for name, _, ap in cols}
for name, k in per_col.items():
    print(f"{name}: {k} of 28 cells reproduced")
print(f"\n{ok} of {n} Table 10 cells (28 days x 3 columns) reproduced by RandomState(42): "
      "floor(Normal(50,15)) + trunc(Normal(0,5)) noise.")
sys.exit(0 if ok == n else 1)
