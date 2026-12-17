"""
Freight-network validation model: lightweight composite panel vs plywood vs marine birch.
Work sample for the Pace Mayo Data Modeling Analyst role.

Every coefficient is sourced. The composite panel weight is an INPUT, not an assumption:
replace OMNEBOARD_LB with the measured pilot figure.

Sources
  Weight-to-fuel sensitivity  0.4-1.0% fuel per 1,000 lb removed, line-haul level terrain
                              (US DOE Vehicle Technologies ch.10; 0.7-0.9% Aluminum
                              Association via National Academies 2020)
  Diesel CO2 factor           10.21 kg CO2 / gallon  (EPA GHG Emission Factors Hub, Table 2)
  Diesel price                $5.29 / gallon  (EIA on-highway weekly, week ending 2026-12-07)
  Panel weights (3/4" 4x8)    marine plywood 70-80 lb; birch 79-80 lb at 665-680 kg/m3
  Legal GVW                   80,000 lb combination limit
"""
import math

DIESEL_CO2_KG_PER_GAL = 10.21
DIESEL_USD_PER_GAL    = 5.29
TRUCK_MPG_AT_LIMIT    = 6.5          # mpg for a combination loaded to the weight limit
PAYLOAD_LIMIT_LB      = 45000        # usable payload under 80,000 lb GVW
TRAILER_CUBE_FT3      = 3489         # 53' dry van
SHEET_CUBE_FT3        = 32 * 0.0625  # 4x8 ft panel at 3/4 in
SHEETS_BY_CUBE        = TRAILER_CUBE_FT3 / SHEET_CUBE_FT3

SENS = {"low": 0.004, "mid": 0.0075, "high": 0.010}   # fuel fraction per 1,000 lb removed

MATERIALS = {"Marine plywood": 75.0, "Birch plywood": 79.0, "OmneBoard": 40.0}
BASELINE  = "Marine plywood"


def truck_capacity(sheet_lb):
    by_weight = PAYLOAD_LIMIT_LB / sheet_lb
    if by_weight <= SHEETS_BY_CUBE:
        return math.floor(by_weight), "weight"
    return math.floor(SHEETS_BY_CUBE), "cube"


def cube_out_threshold_lb():
    return PAYLOAD_LIMIT_LB / SHEETS_BY_CUBE


def gallons_for_truck(payload_lb, miles, sens):
    """A truck below the weight limit burns less per mile; the coefficient only bites here."""
    relief_klb = (PAYLOAD_LIMIT_LB - payload_lb) / 1000.0
    mpg = TRUCK_MPG_AT_LIMIT * (1 + sens * relief_klb)
    return miles / mpg, mpg


def model(sheet_lb, sheets_shipped, miles, sens):
    cap, binding = truck_capacity(sheet_lb)
    full = sheets_shipped // cap
    rem  = sheets_shipped % cap

    gallons, mpgs = 0.0, []
    for count in ([cap] * full + ([rem] if rem else [])):
        g, mpg = gallons_for_truck(count * sheet_lb, miles, sens)
        gallons += g
        mpgs.append(mpg)

    trucks = full + (1 if rem else 0)
    return {
        "sheet_lb": sheet_lb, "sheets_per_truck": cap, "binding": binding,
        "trucks": trucks, "gallons": gallons,
        "avg_mpg": sum(mpgs) / len(mpgs),
        "co2_kg": gallons * DIESEL_CO2_KG_PER_GAL,
        "fuel_cost": gallons * DIESEL_USD_PER_GAL,
    }


def compare(sheets_shipped, miles, sens):
    rows = {n: model(lb, sheets_shipped, miles, sens) for n, lb in MATERIALS.items()}
    base = rows[BASELINE]
    for r in rows.values():
        r["gal_delta"]  = r["gallons"]   - base["gallons"]
        r["co2_delta"]  = r["co2_kg"]    - base["co2_kg"]
        r["cost_delta"] = r["fuel_cost"] - base["fuel_cost"]
    return rows


def breakeven_premium(sheet_lb, sheets_shipped, miles, sens):
    a = model(MATERIALS[BASELINE], sheets_shipped, miles, sens)
    b = model(sheet_lb,            sheets_shipped, miles, sens)
    return (a["fuel_cost"] - b["fuel_cost"]) / sheets_shipped


def sweep(sheets_shipped, miles, sens, lo=15, hi=85):
    return [(lb, model(float(lb), sheets_shipped, miles, sens)) for lb in range(lo, hi + 1)]


if __name__ == "__main__":
    N, MILES = 10000, 1000
    s = SENS["mid"]
    print(f"Shipment {N:,} panels over {MILES:,} miles | ${DIESEL_USD_PER_GAL}/gal | "
          f"{TRUCK_MPG_AT_LIMIT} mpg at the weight limit")
    print(f"Cube-out threshold {cube_out_threshold_lb():.1f} lb/panel "
          f"({SHEETS_BY_CUBE:.0f} panels fill a 53' van)\n")

    rows = compare(N, MILES, s)
    h = f"{'Material':<17}{'lb':>5}{'/truck':>8}{'limit':>8}{'trucks':>8}{'mpg':>7}{'gallons':>10}{'CO2 t':>8}{'fuel $':>11}"
    print(h); print("-" * len(h))
    for n, r in rows.items():
        print(f"{n:<17}{r['sheet_lb']:>5.0f}{r['sheets_per_truck']:>8}{r['binding']:>8}"
              f"{r['trucks']:>8}{r['avg_mpg']:>7.2f}{r['gallons']:>10,.0f}"
              f"{r['co2_kg']/1000:>8,.1f}{r['fuel_cost']:>11,.0f}")

    om = rows["OmneBoard"]
    print(f"\nOmneBoard vs {BASELINE.lower()}: {om['gal_delta']:+,.0f} gal "
          f"({om['gal_delta']/rows[BASELINE]['gallons']*100:+.1f}%), "
          f"{om['co2_delta']/1000:+,.1f} t CO2, ${om['cost_delta']:+,.0f}")
    print(f"Breakeven price premium per panel over one trip: "
          f"${breakeven_premium(40.0, N, MILES, s):.2f}")

    print("\nFuel coefficient sensitivity (weight-out loads are insensitive by construction):")
    for lb in (40.0, 20.0):
        cap, binding = truck_capacity(lb)
        out = []
        for k in ("low", "mid", "high"):
            r = model(lb, N, MILES, SENS[k])
            out.append(f"{k} {r['gallons']:,.0f} gal")
        print(f"  {lb:.0f} lb panel ({binding}-limited): " + " | ".join(out))

    print("\nDiminishing returns across panel weight:")
    for lb, r in sweep(N, MILES, s, 20, 80):
        if lb % 10 == 0:
            print(f"  {lb:>3} lb  {r['trucks']:>3} trucks  {r['gallons']:>7,.0f} gal  "
                  f"{r['binding']}-limited")
