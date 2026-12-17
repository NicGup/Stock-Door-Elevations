# Stock Door Elevations

Elevation drawings for stock wood and hollow metal doors. There's one image per elevation code, meant to link into the Elevation Drawing tab of the Stock Wd Dr Sell Pricing workbook and a future hollow metal pricing workbook.

## Contents

| Folder | What's in it |
|---|---|
| `wood/` | One PNG + SVG per wood elevation (WD-F, WD-70NL-6X21, WD-70NL-5X26, WD-70NL-7x31-ADA, WD-70NL-5x26-ADA, WD-70V, WD-70HG, WD-70HG-ADA, WD-70FG, WD-70FG-Alt, WD-L, WD-L-Alt, WD-CO) |
| `wood_3068/` | 3/0 x 6/8 wood elevations (WD-68…), Cleary stock cutouts, notes generated from the lite-to-lock check |
| `wood_3080/` | 3/0 x 8/0 wood elevations (WD-80…), same approach |
| `conflict_checks/` | Filled Lite/Lock Calculator PDFs (86 + 161) for every 3068/3080 lite, plus a summary table |
| `hollow_metal_3068/`, `hollow_metal_3070/`, `hollow_metal_3080/` | HM elevations per door size from the stock lite kit list: cutout = kit exposed glass + 2", exposed glass at 43" AFF, 3/4" undercut |
| `drawio/` | One draw.io (diagrams.net) XML file per elevation, dimensioned door only, named like `HM 3068 NL4x25 Non-ADA`; drawn with a 5/8" U/C* (*unless noted) |
| `sheets/` | Combined elevation sheets for each door type (PDF, PNG, SVG) |
| `make_elevations.py` | Script that draws everything |
| `pdf/` | The same elevations as PDFs, same file names |
| `png/` | The same elevations as PNG images (2.5x scale), same file names |
| `make_drawio.py` | Exports the draw.io files and PDFs: `python3 make_drawio.py drawio --pdf pdf --png png` |
| `sets_3068_3080.py`, `conflict.py`, `fill_conflict_tool.py` | 3068/3080 definitions, the calculator's lite-to-lock math, and the calculator filler |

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

Verify sizes against current supplier data before ordering.
