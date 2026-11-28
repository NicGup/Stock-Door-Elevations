# Stock Door Elevations

Elevation drawings for stock wood and hollow metal doors. There's one image per elevation code, meant to link into the Elevation Drawing tab of the Stock Wd Dr Sell Pricing workbook and a future hollow metal pricing workbook.

## Contents

| Folder | What's in it |
|---|---|
| `wood/` | One PNG + SVG per wood elevation (WD-F, WD-70NL-6X21, WD-70NL-5X26, WD-70NL-7x31-ADA, WD-70V, WD-70HG, WD-70HG-ADA, WD-70HG-ADA-FW-161-only, WD-70HG-ADA-FW-86-161, WD-68HG-ADA, WD-70FG, WD-70FG-Alt, WD-80FG, WD-L, WD-L-Alt, WD-CO) |
| `hollow_metal/` | One PNG + SVG per HM elevation (HM-F, HM-NL, HM-V, HM-HG, HM-FG, HM-FG+, HM-L) |
| `sheets/` | Combined elevation sheets for each door type (PDF, PNG, SVG) |
| `make_elevations.py` | Script that draws everything |

`+` in a code is spelled `plus` in file names, e.g. `HM-FGplus.png`.

## Drawing conventions

| | Wood | Hollow Metal |
|---|---|---|
| Net width | 35-3/4" | 35-3/4" |
| Net height | nominal less 3/4" | nominal less 7/8" |
| Undercut | 5/8" | 3/4" |
| Top clearance | 1/8" | 1/8" |
| Glass | cutout with 3/8" bead; exposed glass = cutout less 3/4" | visible glass size |

Each drawing is viewed from the push side, with the hinge edge on the left and the lock edge on the right. The bottom of the visible glass is dimensioned from the finish floor (AFF). Stiles are dimensioned on HG, FG and FG+.

## Updating

All sizes are in the `WOOD`, `HM` and `MAT` tables at the top of `make_elevations.py`. Edit them, then run:

```
python3 make_elevations.py .
```

It needs Python 3 and `rsvg-convert` (librsvg).

Some sizes are still placeholders and must be verified before ordering: WD-80FG, WD-CO and all HM lites and louvers.
