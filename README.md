# Freight panel validation model

A transport model comparing lightweight composite shipping panels against marine plywood
and birch plywood on truck count, diesel burned, CO₂ emitted and fuel cost.

**[Open the interactive version →](https://saraabia.com)**

Built from published DOE, EPA and EIA figures. No proprietary data, no vendor claims.

---

## The finding

Panel loads **weigh out before they cube out**. A 53′ trailer hits the 80,000 lb gross
weight limit long before it runs out of space, so every truck leaves at the same weight
whatever the panel is made of.

This means the saving from a lighter panel does **not** come from a lighter truck burning
less fuel per mile. It comes from needing **fewer trucks**.

On a 10,000-panel shipment over 1,000 miles:

| Material | lb/panel | Panels/truck | Limited by | Trucks | Diesel (gal) | CO₂ (t) | Fuel cost |
|---|---|---|---|---|---|---|---|
| Marine plywood | 75 | 600 | weight | 17 | 2,600 | 26.5 | $13,753 |
| Birch plywood | 79 | 569 | weight | 18 | 2,749 | 28.1 | $14,542 |
| Composite (40 lb) | 40 | 1,125 | weight | 9 | 1,379 | 14.1 | $7,295 |

A 47% reduction in diesel, 12.5 t of CO₂ avoided, and $6,458 saved on a single lane.

### Why this matters for how a pilot gets reported

The weight-to-fuel sensitivity coefficient (0.4–1.0% fuel per 1,000 lb removed) is the
figure most lightweighting studies lead with. For weight-limited freight it is close to
irrelevant, because the payload never changes: it is always at the legal limit.

Reporting the saving through that coefficient understates it by roughly an order of
magnitude. The model makes this explicit by letting you move the coefficient and watch
it do almost nothing to a weight-limited load, and a great deal to a cube-limited one.

### The second finding: a cube-out threshold

Below **25.8 lb per 4×8 panel**, the trailer fills before it reaches the weight limit.
Past that point further lightweighting buys no additional payload and the curve flattens.
If a panel is already under that threshold, the marginal case for more weight reduction
collapses, which is worth establishing before a regulatory submission is written.

---

## Running it

Pure standard library, no dependencies.

```bash
python3 freight_model.py
```

Change the inputs at the top of the file, or call the functions directly:

```python
from freight_model import model, compare, breakeven_premium, cube_out_threshold_lb

compare(sheets_shipped=10000, miles=1000, sens=0.0075)
breakeven_premium(40.0, 10000, 1000, 0.0075)   # $/panel a composite can carry on one trip
cube_out_threshold_lb()                         # 25.8 lb
```

`index.html` is a self-contained interactive version of the same model. No build step,
no dependencies: open it in a browser.

---

## Coefficients and sources

| Input | Value | Source |
|---|---|---|
| Weight-to-fuel sensitivity | 0.4–1.0% per 1,000 lb | US DOE, Vehicle Technologies ch.10. National Academies (2020) give 0.7–0.9% for Class 8, citing the Aluminum Association |
| Diesel CO₂ | 10.21 kg/gal | EPA GHG Emission Factors Hub, mobile combustion. EIA gives 10.19 kg; Federal Register / GEM uses 10.18 kg |
| Diesel price | $5.29/gal | EIA weekly on-highway average, week ending 7 Dec 2026 |
| Marine plywood, ¾″ 4×8 | 75 lb | Midpoint of published 70–80 lb range |
| Birch plywood, ¾″ 4×8 | 79 lb | 18 mm at 665–680 kg/m³ |
| Gross vehicle weight | 80,000 lb | Federal combination limit; 45,000 lb usable payload after tare |
| Trailer volume | 3,489 ft³ | 53′ dry van |

---

## What this model does not carry

Stated plainly, because a transport model on its own does not support a life-cycle claim:

- **Panel trip life and durability.** Decides whether the comparison is per trip or
  amortised over reuse. This is the single largest missing variable.
- **Damage and claim rates.** A panel that fails in transit costs more than its weight saves.
- **Unit panel cost.** The model returns a breakeven premium; it does not know the real price.
- **Backhaul.** Empty or partial return legs change the per-panel figures.
- **Terrain.** The weight coefficient rises to 1.5–2.0% on sustained grades.
- **Manufacturing and end-of-life emissions.** A DOT submission needs these alongside the
  transport figures before any net environmental claim holds.

---

## Why I built it

I wrote this as a work sample while applying for a freight-modelling role, to see whether
I could reach a defensible result on a real question using only public data. The
interesting part turned out not to be the arithmetic but the regime distinction: the
standard coefficient everyone reaches for is the wrong tool for weight-limited freight.

Sara Abia · [saraabia.com](https://saraabia.com)
