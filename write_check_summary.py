"""Write conflict_checks/README.md from the 3068/3080 lite-to-lock checks."""
from sets_3068_3080 import CHECKS, _frac

rows = ["# Lite-to-lock checks — 3068 & 3080 stock wood elevations", "",
        "Checked with the Masonite Lite/Lock Calculator (Elev Conflict Tool) logic: 161 = Cylindrical Lock (Generic), 86 = Mortise Lock (Generic).",
        "Lock centerline from top of door: 3068 — 39-9/16\" (161), 39-15/16\" (86); 3080 — 55-9/16\" (161), 55-15/16\" (86).",
        "Minimum \"B\": 3-1/4\" particleboard / mineral, 1-1/16\" structural composite (non-rated). Filled calculator PDFs for each line are in `conflict_checks/`.", "",
        "| Elevation | Cutout | Top rail | Lock stile | 161 | 86 | Glass AFF | Cleary glass |", "|---|---|---|---|---|---|---|---|"]


def f(v, p):
    s = f"{v:.3f}" if isinstance(v, float) else str(v)
    return s + (" ✓" if p else " ✗")


for c in CHECKS:
    ls = _frac(c["lock"]) if c["lock"] is not None else _frac((35.75 - c["w"]) / 2) + " (ctr)"
    rows.append(f"| {c['title']} | {_frac(c['w'])} x {_frac(c['h'])} | {_frac(c['top'])} | {ls} | "
                f"{f(c['l161'], c['p161'])} | {f(c['l86'], c['p86'])} | {_frac(c['aff'])} | {c['glass'] or 'non-stock'} |")
open("conflict_checks/README.md", "w").write("\n".join(rows) + "\n")
