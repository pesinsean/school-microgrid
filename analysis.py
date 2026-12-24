"""Rebuild every number on the page from the HOMER Pro exports in homer/.

Run: python analysis.py    (needs pandas; writes data.js and prints a summary)
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
HOMER = ROOT / "homer"
NPC, OPEX, CAPEX = "Cost/NPC ($)", "Cost/Operating cost ($/yr)", "Cost/CAPEX ($)"
PV, BATT = "Architecture/PV (kW)", "Architecture/100LI (#)"
PV_MEDIAN, GEN_COST = 3.00, 650  # $/W and $/kW used in the base case


def runs(name):
    """One HOMER results table. The first line of each export is only 'sep=,'."""
    d = pd.read_csv(HOMER / f"Results_{name}.csv", skiprows=1)
    for c in (PV, BATT):
        d[c] = d[c].fillna(0) if c in d else 0
    return d


def hourly(name):
    d = pd.read_csv(HOMER / f"Results_{name}_Electrical_Data.csv", skiprows=[0, 2])
    d["t"] = pd.to_datetime(d["Time"], format="%m/%d/%Y %I:%M:%S %p")
    return d.rename(columns=lambda c: c.replace("Generic Small Genset (size-your-own) ", "Gen "))


def pick(d, pv=0, batt=0, **sens):
    """NPC of one design. sens: position of a sensitivity column -> value."""
    q = d[(d[PV] == pv) & (d[BATT] == batt)]
    for col, v in sens.items():
        q = q[(q[f"Sensitivity/{col}"] - v).abs() < 1e-9]
    assert len(q) == 1, (pv, batt, sens, len(q))
    return q.iloc[0]


def case(d, grid_only, **sens):
    gen = pick(d, **sens)[NPC]
    return {"resilience": gen - grid_only, "battery": pick(d, 0, 1, **sens)[NPC] - gen, "solar": pick(d, 25, 0, **sens)[NPC] - gen}


def build():
    grid, base = runs("GRID_ONLY").iloc[0], runs("BASE")
    gen = pick(base)
    factor = grid[NPC] / grid[OPEX]  # converts a yearly cost to 25-year net present cost
    b, g = hourly("Base"), hourly("Grid_Only")
    out = (g["Grid Purchases"] == 0).to_numpy()
    runs_, start = [], None
    for i, x in enumerate([*out, False]):
        if x and start is None:
            start = i
        if not x and start is not None:
            runs_.append((i - start, start))
            start = None
    longest, i0 = max(runs_)
    lo, hi = i0 - 24, i0 + longest + 24
    demand = b["AC Primary Load"] + b["Deferrable Load Served"]
    extra = gen[NPC] - grid[NPC]
    facts = {
        "outageHours": int(out.sum()), "outageEvents": len(runs_), "longestOutage": longest,
        "unmetWithGenerator": round(float((demand - b["Total Electrical Load Served"]).abs().sum()), 1),
        "unmetGridOnly": round(float(g["Unmet Electrical Load"].sum())),
        "unmetGridOnlyJanuary": round(float(g["Unmet Electrical Load"][i0:i0 + longest].sum())),
        "extraNPC": round(float(extra)), "extraPerYear": round(float(extra / factor)), "extraPerOutageHour": round(float(extra / factor / out.sum()), 1),
    }
    co2 = "System/CO₂ (kg/yr)"
    grid_co2 = grid["Grid/Energy Purchased (kWh)"] * 0.036 / 1000  # 36 g CO2e/kWh
    row = lambda n, r, c: {"name": n, "capex": float(r[CAPEX]), "npc": float(r[NPC]), "lcoe": round(float(r["Cost/LCOE ($/kWh)"]), 3), "co2": round(float(c), 1)}
    systems = [row("Grid only", grid, grid_co2)] + [
        row(n, pick(base, p, k), pick(base, p, k)[co2] / 1000)
        for n, p, k in (("Grid + generator", 0, 0), ("+ 25 kW solar", 25, 0), ("+ battery", 0, 1), ("+ solar and battery", 25, 1))]

    # What-if cases. Each option's extra cost is measured against grid + generator in the same case.
    G = grid[NPC]
    gc, gas, dr, gp, pv, ba = (runs(f"{n}_Sensitivities") for n in ("Generator_Cost", "Gas_Price", "Discount_Rate", "Grid_Price", "PV_Price", "Battery"))
    cases = {"gen": [], "gas": [], "disc": [], "grid": [], "solar": [], "battery": []}
    for m in (1, 1.45, 2.29, 3.35):
        cases["gen"].append({"label": f"${GEN_COST * m:,.0f}/kW", "base": m == 1, **case(gc, G, **{"Gen50 Capital Cost Multiplier (*)": m, "Gen50 Replacement Cost Multiplier (*)": m})})
    for v in (0.43, 0.505, 0.64):
        cases["gas"].append({"label": f"${v:g}/m³", "base": v == 0.505, **case(gas, G, **{"Natural Gas Fuel Price ($/m³)": v})})
    for v in (3, 4.5, 6, 7.5):
        s = {"NominalDiscountRate (%)": v}
        q = pick(dr, **s)
        cases["disc"].append({"label": f"{v:g}%", "base": v == 4.5, **case(dr, grid[OPEX] * (q[NPC] - q[CAPEX]) / q[OPEX], **s)})
    for v in (0.0783, 0.094, 0.1096):
        go = G + grid["Grid/Energy Purchased (kWh)"] * (v - 0.0783) * factor
        cases["grid"].append({"label": f"{v * 100:.1f}¢/kWh", "base": v == 0.0783, **case(gp, go, **{"Power Price ($/kWh)": v, "Demand Rate ($/kW/mo)": 9.5})})
    col = "PV Capital Cost Multiplier (*)"
    m25 = lambda m: pick(pv, 25, 0, **{col: m})[NPC] - pick(pv, **{col: m})[NPC]
    batt = pick(base, 0, 1)[NPC] - gen[NPC]
    for m, credit in ((0.786, 0), (1, 0), (1.359, 0), (0.786, 1), (1, 1), (1.359, 1)):
        k = round(m * (0.7 if credit else 1), 3)
        # HOMER chose 150 kW at 0.55, above the 25 kW net-metering cap, so that point follows the straight line through 0.70 and 1.00.
        s = m25(0.7) - (0.7 - 0.55) * (m25(1) - m25(0.7)) / 0.3 if k == 0.55 else m25(k)
        cases["solar"].append({"label": f"${PV_MEDIAN * m:.2f}/W" + (" + 30% credit" if credit else ""), "base": k == 1, "resilience": extra, "battery": batt, "solar": s})
    for lab, c, r in (("$420/kWh", 0.456, 0.651), ("$645/kWh", 0.7, 1), ("$837/kWh", 0.908, 1.298)):
        cases["battery"].append({"label": lab, "base": r == 1, **case(ba, G, **{"100LI Capital Cost Multiplier (*)": c, "100LI Replacement Cost Multiplier (*)": r, "100LI O&M Cost Multiplier (*)": r})})
    for rows in cases.values():
        for r in rows:
            r.update({k: round(float(r[k])) for k in ("resilience", "battery", "solar")})
    storm = {"start": str(b["t"][lo]), "outFrom": 24, "outTo": 24 + longest,
             "load": [round(float(x), 1) for x in b["Total Electrical Load Served"][lo:hi]]}
    return {"facts": facts, "systems": systems, "cases": cases, "storm": storm}


if __name__ == "__main__":
    data = build()
    (ROOT / "data.js").write_text("// Made by analysis.py from homer/. Don't edit by hand.\nconst DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
    print(json.dumps(data["facts"], indent=1))
    for k, rows in data["cases"].items():
        print(k, *(f"\n   {r['label']:<22} resilience {r['resilience']:>9,}  solar {r['solar']:>+8,}  battery {r['battery']:>+8,}" for r in rows))
