"""Consistency checks on Table 10 that need no generator beyond NumPy's seeded stream
(items 1-2 use it only to count matches at other positions). Prints numbered observations."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PUB = HERE / "BMC-Health-Services-Research-2026-PMC13202737-10.1186--s12913-025-13517-8-pacu-admissions.csv"
rows = list(csv.DictReader(open(PUB, encoding="utf-8")))
days = [r for r in rows if r["Date"] not in ("Mean", "SD")]
summ = {r["Date"]: r for r in rows if r["Date"] in ("Mean", "SD")}
A = np.array([int(r["Actual Admissions"]) for r in days])
F = np.array([int(r["Forecast Admissions"]) for r in days])
E = np.array([int(r["Absolute Error"]) for r in days])
rs = np.random.RandomState(42)
z = rs.standard_normal(3000)

print("1. Absolute Error = |Actual - Forecast| on all 28 rows:", bool((np.abs(A - F) == E).all()))
d = F - A
print("   Forecast - Actual vs standard normals at stream positions 28-55: "
      f"r = {np.corrcoef(d, z[28:56])[0, 1]:.4f}; int(5*z) equals it on {int((np.trunc(5 * z[28:56]) == d).sum())} of 28 rows")
best = sorted((int((np.trunc(5 * z[o:o + 28]) == d).sum()), o) for o in range(0, 3000 - 28) if o != 28)[-3:]
print(f"   best match count at any other start position 0-2971: {best[-1][0]} of 28 (positions {[b[1] for b in best]})")
print("   Actual = floor(50 + 15 z) on positions 0-27 equals the column on",
      int((np.floor(50 + 15 * z[:28]) == A).sum()), "of 28 rows")
print("   Forecast = Actual + trunc(5 z[28:56]) equals the column on",
      int((A + np.trunc(5 * z[28:56]) == F).sum()), "of 28 rows")
for s in (4, 4.5, 5, 5.5, 6):
    print(f"   noise scale {s}: matches on", ", ".join(
        f"{nm} {int((fn(s * z[28:56]) == d).sum())}" for nm, fn in (("trunc", np.trunc), ("round", np.round), ("floor", np.floor))),
        "of 28 rows")

print("\n2. Printed Mean / SD rows vs recomputed from the 28 printed rows (sample SD, ddof=1):")
for name, x in (("Actual Admissions", A), ("Forecast Admissions", F), ("Absolute Error", E)):
    print(f"   {name}: printed mean {summ['Mean'][name]}, SD {summ['SD'][name]}; "
          f"recomputed mean {x.mean():.2f}, SD {x.std(ddof=1):.2f}")
raw = 50 + 15 * z[:28]
print(f"   from the unrounded draws 50 + 15 z: mean {raw.mean():.2f}, SD {raw.std(ddof=1):.2f} (printed 47.4 / 14.8)")

a_floor = np.floor(50 + 15 * z)
hits = [(off, n) for n in range(5, 200) for off in range(0, 100)
        if abs(a_floor[off:off + n].mean() - 47.4) < 0.05 and abs(a_floor[off:off + n].std(ddof=1) - 14.8) < 0.05]
print("   slices floor(50 + 15 z)[start:start+n], start 0-99, n 5-199, with mean 47.4 and SD 14.8 (within 0.05):", hits)

print("\n3. Statistics in the text vs the 28 rows of Table 10:")
print(f"   r(Actual, Forecast) = {np.corrcoef(A, F)[0, 1]:.3f} (text: r = 0.952)")
print(f"   MAPE = {100 * np.mean(np.abs(A - F) / A):.1f}% (text: 12.3%)")
print(f"   mean(Forecast - Actual) = {np.mean(F - A):.2f} (text, Bland-Altman mean difference: 1.2)")
print(f"   share of days with Forecast > Actual = {100 * np.mean(F > A):.1f}% (text: 22.7%); max overshoot = {int((F - A).max())} (text: +19)")
print(f"   MAE = {E.mean():.2f}, RMSE = {np.sqrt(np.mean((A - F) ** 2)):.2f}, "
      f"R2 = {1 - np.sum((A - F) ** 2) / np.sum((A - A.mean()) ** 2):.3f} "
      "(Table 8 means: MAE 11.14, RMSE 14.53, R2 0.75; text for the SARIMA model: RMSE 14.3, MAE 11.9, R2 0.44)")

print("\n4. Staffing at 1 nurse per 10 patients (text: matched on 64.3% of days, over 32.1%, under 3.6%):")
for nm, fn in (("ceil", np.ceil), ("round", np.round), ("floor", np.floor)):
    na, nf = fn(A / 10), fn(F / 10)
    print(f"   {nm}: matched {100 * np.mean(na == nf):.1f}%, forecast above actual {100 * np.mean(nf > na):.1f}%, "
          f"forecast below actual {100 * np.mean(nf < na):.1f}%")

print("\n5. Table 10 against Table 8 (five-fold test windows; Table 8 MAE / RMSE / R2 per fold):")
t8 = {1: (16.33, 20.72, 0.63), 2: (10.35, 13.14, 0.78), 3: (11.94, 15.66, 0.69), 4: (7.77, 9.27, 0.88), 5: (9.30, 13.85, 0.75)}
# Table 8 test windows: 12-06..12-11, 12-12..12-17, 12-18..12-23, 12-24..12-29, 12-30..01-02
edges = [(0, 6), (6, 12), (12, 18), (18, 24), (24, 28)]
for k, (lo, hi) in enumerate(edges, 1):
    a, f = A[lo:hi], F[lo:hi]
    mae = np.mean(np.abs(a - f))
    rmse = np.sqrt(np.mean((a - f) ** 2))
    print(f"   Fold {k} ({days[lo]['Date']} to {days[hi - 1]['Date']}): Table 10 MAE {mae:.2f}, RMSE {rmse:.2f}; "
          f"Table 8 MAE {t8[k][0]}, RMSE {t8[k][1]}, R2 {t8[k][2]}")
print("   Table 8 reports MAE 7.8-16.3 per fold; the Table 10 errors over the same dates are smaller in every fold.")

print("\n6. Table 11 ('Actual' for the same 28 dates, LSTM table) vs Table 10 'Actual Admissions':")
# transcribed from Table 11 ('Actual' column) of the article XML
t11 = [65, 34, 70, 36, 65, 18, 14, 53, 33, 85, 30, 64, 14, 25, 46, 36, 70, 39, 53, 28, 23, 46, 36, 70, 39, 53, 0, 0]
t11 = np.array(t11)
print(f"   identical on {int((t11 == A).sum())} of 28 dates; r = {np.corrcoef(t11, A)[0, 1]:.2f}; "
      f"means {t11.mean():.1f} vs {A.mean():.1f}; Table 11 has 0 on 2022-01-01 and 2022-01-02")
print("   Table 11 repeats a run of values: rows 17-19 and rows 24-26 are both", t11[16:19].tolist(),
      "and rows 3, 17 and 24 are all", int(t11[2]), "(equal:", bool(t11[2] == t11[16] == t11[23]) and t11[16:19].tolist() == t11[23:26].tolist(), ")")

print("\n7. Table 11 'Actual' and 'Predicted' against NumPy legacy streams (best |r| over seeds 0-199 and start positions 0-299;")
print("   a true affine match gives |r| near 1; two columns of 28 values, normal and uniform draws):")
t11_pred = np.array([45.499760, 46.696907, 59.829048, 40.399448, 47.558418, 32.059555, 41.802914, 55.430405, 48.648380,
                     59.806633, 44.684364, 45.153774, 25.813965, 32.280933, 50.855625, 51.369106, 65.685677, 41.127823,
                     45.096638, 26.197081, 35.985806, 46.932354, 49.309685, 59.284832, 44.138470, 43.130573, 31.875137,
                     34.662132])
for label, col in (("Actual", t11.astype(float)), ("Predicted", t11_pred)):
    for kind in ("normal", "uniform"):
        best = (0.0, None, None)
        for seed in range(200):
            r_ = np.random.RandomState(seed)
            s_ = r_.standard_normal(330) if kind == "normal" else r_.random_sample(330)
            for off in range(300):
                c = abs(np.corrcoef(col, s_[off:off + 28])[0, 1])
                if c > best[0]:
                    best = (c, seed, off)
        print(f"   {label}, {kind}: best |r| = {best[0]:.3f} (seed {best[1]}, start {best[2]})")
