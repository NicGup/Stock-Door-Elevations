"""Generate stock door elevation drawings (wood + hollow metal) as SVG/PNG/PDF.

All dimensions are inches. Edit the tables below and re-run:
    python3 make_elevations.py out
"""
import os, subprocess

S = 6.0                       # px per inch
GAP_MIN = 9                   # min px for undercut / top gaps (drawn exaggerated so they read)
PAD_L, PAD_R, PAD_T = 120, 230, 80
FONT = "DejaVu Sans, Arial, sans-serif"

NET_W = 35.75                 # net width, wood and metal
TOP_CLR = 0.125               # clearance at head of door, wood and metal
MAT = {
    # undersize = nominal height minus net height; undercut = gap to finish floor
    "WD": dict(name="Wood",         undersize=0.75,  undercut=0.625, bead=0.375),
    "HM": dict(name="Hollow Metal", undersize=0.875, undercut=0.75,  bead=0.0),
}

# Opening keys: kind (lite|louver|cutout), w, h, top (door top to opening top)
#   or bottom (door bottom to opening bottom), lock (lock edge to opening;
#   omit = centred).  Wood lite/cutout w x h = CUTOUT size; exposed glass =
#   cutout - 2 x bead.  HM lite w x h = visible glass.
WOOD = [
    ("WD-F",   "Flush",                     84, []),
    ("WD-70NL-6X21",  "Narrow Lite",               84, [dict(kind="lite", w=6.125, h=21.125, top=12.125, lock=6)],
        ["* Particleboard & mineral core comply with factory warranty for 86 & 161 preps",
         "* Stock Cleary glass size", ("* Not ADA compliant", "#c0392b")]),
    ("WD-70NL-5X26",  "Narrow Lite",               84, [dict(kind="lite", w=5.125, h=26.125, top=12.125, lock=7)],
        ["* Particleboard & mineral core comply with factory warranty for 86 & 161 preps",
         "* Stock Cleary glass size", ("* Not ADA compliant", "#c0392b")]),
    ("WD-70NL-7x31-ADA",  "Narrow Lite",               84, [dict(kind="lite", w=7.125, h=31.125, top=10.125, lock=8)],
        ["* Particleboard & mineral core comply with factory warranty for 86 & 161 preps",
         "* Stock Cleary glass size", "* ADA compliant"]),
    ("WD-70V",   "Vision Lite",               84, [dict(kind="lite", w=11.125, h=11.125, top=16, stiles=True)],
        ["* Stock Cleary glass size"]),
    ("WD-70HG",  "Half Glass",                84, [dict(kind="lite", w=24, h=30, top=7.125, stiles=True)],
        ["* Particleboard core complies with factory warranty for 86 & 161 prep",
         "* Stock Cleary glass size", ("* Not ADA compliant", "#c0392b")]),
    ("WD-70HG-ADA", "Half Glass ADA",          84, [dict(kind="lite", w=23.125, h=31.125, top=10.125, stiles=True)],
        [("* Particleboard core does not comply with factory warranty with 86 or 161 prep", "#c0392b"), "* Visible lite 43\" above finish floor", "* Stock Cleary glass size"]),
    ("WD-70HG-ADA-FW-161-only", "Half Glass ADA  -  22-1/8\" x 34-7/16\" cutout", 84,
        [dict(kind="lite", w=22.125, h=34.4375, top=6.8125, stiles=True)],
        [[("* Particleboard core complies with factory warranty", None)],
         [("with 161 prep, ", None), ("but not 86 prep", "#c0392b")],
         "* Visible lite 43\" above finish floor", ("* Not a stock Cleary glass size", "#c0392b")],
        "WD-70HG-ADA FW 161 only"),
    ("WD-70HG-ADA-FW-86-161", "Half Glass ADA  -  19-1/2\" x 33-1/8\" cutout", 84,
        [dict(kind="lite", w=19.5, h=33.125, top=8.125, stiles=True)],
        ["* Particleboard core complies with factory warranty",
         "* Visible lite 43\" above finish floor", ("* Not a stock Cleary glass size", "#c0392b")],
        "WD-70HG-ADA FW 86 & 161"),
    ("WD-68HG-ADA", "Half Glass ADA",        80, [dict(kind="lite", w=23.125, h=29.125, top=8.125, stiles=True)],
        [("* Particleboard core does not comply with factory warranty with 86 prep", "#c0392b"),
         "* Visible lite 43\" above finish floor", "* Stock Cleary glass size"]),
    ("WD-70FG",  "FG / SCLC (Full Glass)",    84, [dict(kind="lite", w=24, h=66, top=7, stiles=True)],
        ["* Structural composite lumber core complies with factory warranty for 86 & 161 preps",
         "* Stock Cleary glass size"]),
    ("WD-70FG-Alt",  "FG / SCLC (Full Glass)",    84, [dict(kind="lite", w=23.125, h=63.125, top=7, stiles=True)],
        ["* Structural composite lumber core complies with factory warranty for 86 & 161 preps",
         "* Stock Cleary glass size"]),
    ("WD-80FG", "FG / SCLC + (Full Glass)",  96, [dict(kind="lite", w=24, h=78, top=7, stiles=True)]),
    ("WD-L",   "Bottom Louver",             84, [dict(kind="louver", w=24, h=24, bottom=8.75, stiles=True)]),
    ("WD-L-Alt", "Bottom Louver",           84, [dict(kind="louver", w=24, h=18, bottom=14.75, stiles=True)]),
    ("WD-CO",  "Cutout Only (no kit)",      84, [dict(kind="cutout", w=22, h=62, top=10, varies=True, no_rails=True)]),
]
HM = [
    ("HM-F",   "Flush",                     84, []),
    ("HM-NL",  "Narrow Lite",               84, [dict(kind="lite", w=4, h=25, top=10, lock=6)]),
    ("HM-V",   "Vision Lite",               84, [dict(kind="lite", w=10, h=10, top=16)]),
    ("HM-HG",  "Half Glass",                84, [dict(kind="lite", w=24, h=34, top=10, stiles=True)]),
    ("HM-FG",  "Full Glass",                84, [dict(kind="lite", w=24, h=66, top=7, stiles=True)]),
    ("HM-FG+", "Full Glass +",              96, [dict(kind="lite", w=24, h=78, top=7, stiles=True)]),
    ("HM-L",   "Bottom Louver",             84, [dict(kind="louver", w=24, h=24, bottom=6)]),
]

def frac(x):
    """Inches with 1/8 fractions: 83.25 -> 83-1/4\" ; 0.625 -> 5/8\"."""
    whole = int(x + 1e-9); n = round((x - whole) * 16)
    if n == 16: whole += 1; n = 0
    from math import gcd
    f = "" if n == 0 else f"{n // gcd(n, 16)}/{16 // gcd(n, 16)}"
    if not f: return f'{whole}"'
    return f'{f}"' if whole == 0 else f'{whole}-{f}"'

def ft(x):
    return f"{int(x // 12)}'-{frac(x % 12)}"

def dim_h(x1, x2, y, text, ext_from=None):
    out = []
    if ext_from is not None:
        for x in (x1, x2):
            out.append(f'<line x1="{x}" y1="{ext_from}" x2="{x}" y2="{y + (5 if y > ext_from else -5)}" class="ext"/>')
    out.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="dim" marker-start="url(#a)" marker-end="url(#a)"/>')
    out.append(f'<text x="{(x1+x2)/2}" y="{y-5}" class="dt" text-anchor="middle">{text}</text>')
    return out

def dim_v(y1, y2, x, text, ext_from=None, side="left", small=False):
    out = []
    if ext_from is not None:
        for y in (y1, y2):
            out.append(f'<line x1="{ext_from}" y1="{y}" x2="{x + (-5 if side == "left" else 5)}" y2="{y}" class="ext"/>')
    if small:   # too short for arrows inside: arrows pointing in from outside
        out.append(f'<line x1="{x}" y1="{y1-16}" x2="{x}" y2="{y1}" class="dim" marker-end="url(#a)"/>')
        out.append(f'<line x1="{x}" y1="{y2+16}" x2="{x}" y2="{y2}" class="dim" marker-end="url(#a)"/>')
        tx = x + (8 if side == "right" else -8)
        anchor = "start" if side == "right" else "end"
        out.append(f'<text x="{tx}" y="{y1-6}" class="dt" text-anchor="{anchor}">{text}</text>')
        return out
    out.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" class="dim" marker-start="url(#a)" marker-end="url(#a)"/>')
    if side == "right" and abs(y2 - y1) < len(text) * 6.5 + 10:   # too short: horizontal text
        out.append(f'<text x="{x+6}" y="{(y1+y2)/2+4}" class="dt">{text}</text>')
        return out
    tx = x - 6 if side == "left" else x + 6
    out.append(f'<text x="{tx}" y="{(y1+y2)/2}" class="dt" text-anchor="middle" '
               f'transform="rotate(-90 {tx} {(y1+y2)/2})">{text}</text>')
    return out

def door_svg(code, name, nominal_h, openings, mat, extra=(), title=None):
    m = MAT[mat]; wood = mat == "WD"
    w, h, uc, bead = NET_W, nominal_h - m["undersize"], m["undercut"], m["bead"]
    dw, dh = w * S, h * S
    x0, y0 = PAD_L, PAD_T
    floor = y0 + dh + max(uc * S, GAP_MIN)
    W = PAD_L + dw + PAD_R
    H = int(floor + 232)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'''<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,2 L10,5 L0,8" fill="none" stroke="#333" stroke-width="1.4"/></marker>
<pattern id="glass" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<line x1="0" y1="0" x2="0" y2="14" stroke="#8fb3d1" stroke-width="1"/></pattern>
<pattern id="flr" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<line x1="0" y1="0" x2="0" y2="10" stroke="#999" stroke-width="1"/></pattern></defs>
<style>
.door{{fill:{'#f3e6cf' if wood else '#e9ecef'};stroke:#222;stroke-width:2.2}}
.glass{{fill:#dcebf7}} .bead{{fill:#d4b27e;stroke:#222;stroke-width:.8}}
.cutln{{fill:none;stroke:#222;stroke-width:1.6}} .kit{{fill:none;stroke:#222;stroke-width:1}}
.louv{{fill:#fff;stroke:#222;stroke-width:1.6}} .slat{{stroke:#555;stroke-width:1}}
.cut{{fill:#fff;stroke:#c0392b;stroke-width:1.6;stroke-dasharray:6 4}}
.dim{{stroke:#333;stroke-width:1}} .ext{{stroke:#999;stroke-width:.8}}
.dt{{font:11px {FONT};fill:#222}} .lbl{{font:10px {FONT};fill:#555}}
.code{{font:bold 22px {FONT};fill:#111}} .name{{font:13px {FONT};fill:#333}}
.note{{font:bold 12px {FONT};fill:#1f5f8b}} .sub{{font:11px {FONT};fill:#666}}
</style>''',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<rect x="{x0}" y="{y0}" width="{dw}" height="{dh}" class="door"/>']

    if wood:
        for i in range(1, 9):
            gx = x0 + dw * i / 9
            p.append(f'<path d="M{gx},{y0+4} q6,{dh/3} -2,{dh/1.6} t3,{dh/2.8}" fill="none" stroke="#d9c39c" stroke-width=".8"/>')
    else:
        for gx in (x0 + 3, x0 + dw - 3):
            p.append(f'<line x1="{gx}" y1="{y0}" x2="{gx}" y2="{y0+dh}" stroke="#999" stroke-width=".8"/>')

    # finish floor
    p.append(f'<rect x="{x0-70}" y="{floor}" width="{dw+140}" height="10" fill="url(#flr)"/>')
    p.append(f'<line x1="{x0-70}" y1="{floor}" x2="{x0+dw+70}" y2="{floor}" stroke="#222" stroke-width="1.6"/>')
    p.append(f'<text x="{x0+dw+70}" y="{floor+24}" class="lbl" text-anchor="end">FINISH FLOOR</text>')
    # head clearance line (mirror of the floor line)
    head = y0 - max(TOP_CLR * S, GAP_MIN)
    p.append(f'<rect x="{x0-70}" y="{head-10}" width="{dw+140}" height="10" fill="url(#flr)"/>')
    p.append(f'<line x1="{x0-70}" y1="{head}" x2="{x0+dw+70}" y2="{head}" stroke="#222" stroke-width="1.6"/>')

    # hinges (hinge edge left) - lever drawn last
    hinge_pts = [5, 5 + (h - 15) / 2, h - 10] if nominal_h <= 90 else [5, 29, 53, h - 10]
    for hy in hinge_pts:
        p.append(f'<rect x="{x0-4}" y="{y0+hy*S}" width="5" height="{4.5*S}" fill="#666"/>')
    ly, lx = y0 + dh - (38 - uc) * S, x0 + dw - 2.75 * S
    lever = [f'<circle cx="{lx}" cy="{ly}" r="6" fill="#666"/>',
             f'<rect x="{lx-26}" y="{ly-3}" width="26" height="6" rx="3" fill="#666"/>']
    p.append(f'<text x="{x0+6}" y="{y0+dh-8}" class="lbl">HINGE</text>')
    p.append(f'<text x="{x0+dw-6}" y="{y0+dh-8}" class="lbl" text-anchor="end">LOCK</text>')

    # overall net dims + undercut
    p += dim_h(x0, x0 + dw, floor + 45, f'NET {frac(w)}', ext_from=floor + 2)
    p += dim_v(y0, y0 + dh, x0 - 50, f'NET {frac(h)}  ({ft(h)})', ext_from=x0 - 2, side="left")
    p += dim_v(y0 + dh, floor, x0 - 22, f'{frac(uc)} U/C', ext_from=x0 - 2, side="left", small=True)
    p += dim_v(head, y0, x0 - 22, f'{frac(TOP_CLR)} TOP', side="left", small=True)

    notes = []
    for o in openings:
        ow, oh = o["w"], o["h"]
        top = o["top"] if "top" in o else h - o["bottom"] - oh
        lock = o.get("lock")
        ox = x0 + (dw - ow * S) / 2 if lock is None else x0 + dw - (lock + ow) * S
        oy = y0 + top * S
        rw, rh = ow * S, oh * S
        rx = x0 + dw + 28
        kind = o["kind"]
        if kind == "lite":
            if wood:
                b = bead * S
                p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" class="bead"/>')
                p.append(f'<rect x="{ox+b}" y="{oy+b}" width="{rw-2*b}" height="{rh-2*b}" class="glass"/>')
                p.append(f'<rect x="{ox+b}" y="{oy+b}" width="{rw-2*b}" height="{rh-2*b}" fill="url(#glass)" opacity=".7"/>')
                p.append(f'<rect x="{ox+b}" y="{oy+b}" width="{rw-2*b}" height="{rh-2*b}" fill="none" stroke="#222" stroke-width=".8"/>')
                p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" class="cutln"/>')
                ew, eh = ow - 2 * bead, oh - 2 * bead
                vis_bottom = h - top - oh + bead
                notes.append(f'Exposed glass {frac(ew)} x {frac(eh)}  (cutout less 3/4")')
                cap = "CUTOUT"
            else:
                p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" class="glass"/>')
                p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" fill="url(#glass)" opacity=".7"/>')
                p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" class="cutln"/>')
                p.append(f'<rect x="{ox-4}" y="{oy-4}" width="{rw+8}" height="{rh+8}" class="kit"/>')
                vis_bottom = h - top - oh
                notes.append(f'Visible glass {frac(ow)} x {frac(oh)}')
                cap = "VISIBLE GLASS"
            # bottom of visible glass above finish floor
            gy = y0 + dh - vis_bottom * S
            p += dim_v(gy, floor, rx + 80, f'{frac(uc + vis_bottom)} AFF to glass', ext_from=ox + rw, side="right")
        elif kind == "louver":
            p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" class="louv"/>')
            yy = oy + 6
            while yy < oy + rh - 3:
                p.append(f'<line x1="{ox+4}" y1="{yy}" x2="{ox+rw-4}" y2="{yy}" class="slat"/>')
                yy += 7
            notes.append(f'Louver cutout {frac(ow)} x {frac(oh)}')
            cap = "LOUVER"
            p += dim_v(oy + rh, y0 + dh, rx + 40, frac(h - top - oh), ext_from=ox + rw, side="right")
        else:
            p.append(f'<rect x="{ox}" y="{oy}" width="{rw}" height="{rh}" class="cut"/>')
            notes.append('Cutout size varies (per order, no glass)' if o.get("varies")
                         else f'Cutout {frac(ow)} x {frac(oh)} (size per order, no glass)')
            cap = "CUTOUT"

        # opening size + location
        wtxt, htxt = ("VARIES", "VARIES") if o.get("varies") else (frac(ow), frac(oh))
        p += dim_v(oy, oy + rh, rx, htxt, ext_from=ox + rw + 2, side="right")
        if kind != "louver" and not o.get("no_rails"):
            p += dim_v(y0, oy, rx + 40, frac(top), ext_from=x0 + dw + 2, side="right")
            # bottom of door to bottom of cutout / opening
            p += dim_v(oy + rh, y0 + dh, rx + 40, frac(h - top - oh), ext_from=x0 + dw + 2, side="right")
        p += dim_h(ox, ox + rw, y0 - 26, wtxt, ext_from=oy - 2)
        if o.get("stiles"):   # hinge stile + lock stile, in line with the opening width
            p += dim_h(x0, ox, y0 - 26, frac((ox - x0) / S), ext_from=y0 - 2)
            p += dim_h(ox + rw, x0 + dw, y0 - 26, frac((x0 + dw - ox - rw) / S), ext_from=y0 - 2)
            p.append(f'<text x="{x0+(ox-x0)/2}" y="{y0-44}" class="lbl" text-anchor="middle">HINGE STILE</text>')
            p.append(f'<text x="{ox+rw+(x0+dw-ox-rw)/2}" y="{y0-44}" class="lbl" text-anchor="middle">LOCK STILE</text>')
        if lock is not None:
            p += dim_h(ox + rw, x0 + dw, y0 - 50, frac(lock), ext_from=y0 - 2)
        p.append(f'<text x="{ox+rw/2}" y="{oy+rh+15}" class="lbl" text-anchor="middle">{cap}</text>')

    p += lever
    by = floor + 85
    p.append(f'<text x="{x0+dw/2}" y="{by}" class="code" text-anchor="middle">{(title or code).replace("&", "&amp;")}</text>')
    p.append(f'<text x="{x0+dw/2}" y="{by+19}" class="name" text-anchor="middle">{name}</text>')
    if notes and (wood or True):
        p.append(f'<text x="{x0+dw/2}" y="{by+37}" class="note" text-anchor="middle">{notes[0]}</text>')
    lines = []
    for t in extra:                 # "text" | ("text", "#color") | [("seg", color), ...]
        if isinstance(t, list):
            lines.append((t, "segs")); continue
        t, col = (t, None) if isinstance(t, str) else t
        if len(t) > 52:             # wrap long notes onto two lines
            cut = t.rfind(" ", 0, len(t) // 2 + 6)
            lines += [(t[:cut], col), ("   " + t[cut + 1:], col)]
        else:
            lines.append((t, col))
    for i, (t, col) in enumerate(lines):
        if col == "segs":
            spans = "".join((f'<tspan style="fill:{c}">{x}</tspan>' if c else f'<tspan>{x}</tspan>') for x, c in ((x.replace('&', '&amp;').replace(' ', '&#160;'), c) for x, c in t))
            p.append(f'<text x="{x0+dw/2}" y="{by+55+i*17}" class="note" text-anchor="middle" xml:space="preserve">{spans}</text>')
            continue
        fill = f' fill="{col}" style="fill:{col}"' if col else ""
        p.append(f'<text x="{x0+dw/2}" y="{by+55+i*17}" class="note" text-anchor="middle"{fill}>{t.replace("&", "&amp;")}</text>')
    by += 17 * len(lines)
    nom = f"{int(NET_W//12+1)}/0 x {nominal_h//12}/{nominal_h%12}"
    p.append(f'<text x="{x0+dw/2}" y="{by+55}" class="sub" text-anchor="middle">'
             f'{m["name"]}  •  Nominal {nom}  •  Net {frac(w)} x {frac(h)}  •  {frac(uc)} undercut</text>')
    p.append('</svg>')
    return "\n".join(p), W, H

def main(out):
    from sets_3068_3080 import WOOD68, WOOD80
    os.makedirs(out, exist_ok=True)
    SETS = [("WD", WOOD, "wood", "Stock Wood Door Elevations  -  3/0 x 7/0", "WD_3070_elevation_sheet"),
            ("WD", WOOD68, "wood_3068", "Stock Wood Door Elevations  -  3/0 x 6/8", "WD_3068_elevation_sheet"),
            ("WD", WOOD80, "wood_3080", "Stock Wood Door Elevations  -  3/0 x 8/0", "WD_3080_elevation_sheet"),
            ("HM", HM, "hollow_metal", "Stock Hollow Metal Door Elevations", "HM_elevation_sheet")]
    for mat, rows, folder, title, sheet_name in SETS:
        d = os.path.join(out, folder)
        os.makedirs(d, exist_ok=True)
        cards = []
        for code, name, nh, ops, *extra in rows:   # extra = [notes, display title]
            svg, W, H = door_svg(code, name, nh, ops, mat, *extra)
            fn = code.replace("+", "plus")
            sp = os.path.join(d, fn + ".svg")
            open(sp, "w").write(svg)
            subprocess.run(["rsvg-convert", "-z", "2", "-o", os.path.join(d, fn + ".png"), sp], check=True)
            cards.append((sp, W, H))
        cols = 4
        cw = max(c[1] for c in cards); ch = max(c[2] for c in cards)
        nrows = (len(cards) + cols - 1) // cols
        SW, SH = cw * cols, ch * nrows + 90
        m = MAT[mat]
        spec = (f'Net width {frac(NET_W)}  •  Net height = nominal less {frac(m["undersize"])}  •  '
                f'{frac(m["undercut"])} undercut  •  {frac(TOP_CLR)} top clearance' + (f'  •  {frac(m["bead"])} wood bead' if m["bead"] else ""))
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">',
                 f'<rect width="{SW}" height="{SH}" fill="#fff"/>',
                 f'<text x="30" y="46" style="font:bold 30px {FONT}">{title}</text>',
                 f'<text x="{SW-30}" y="34" text-anchor="end" style="font:13px {FONT};fill:#333">{spec}</text>',
                 f'<text x="{SW-30}" y="54" text-anchor="end" style="font:12px {FONT};fill:#777">'
                 f'Viewed from push side  •  AFF = above finish floor  •  Net height excludes undercut and top clearance (gaps shown enlarged)  •  Verify before ordering</text>',
                 f'<line x1="30" y1="66" x2="{SW-30}" y2="66" stroke="#222" stroke-width="2"/>']
        for i, (sp, W, H) in enumerate(cards):
            cx = (i % cols) * cw + (cw - W) / 2
            cy = 80 + (i // cols) * ch + (ch - H)   # align floors within a row
            inner = open(sp).read().split(">", 1)[1].rsplit("</svg>", 1)[0]
            parts.append(f'<svg x="{cx}" y="{cy}" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{inner}</svg>')
        parts.append("</svg>")
        os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
        sheet = os.path.join(out, "sheets", f"{sheet_name}.svg")
        open(sheet, "w").write("\n".join(parts))
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", sheet[:-4] + ".pdf", sheet], check=True)
        subprocess.run(["rsvg-convert", "-z", "1.2", "-o", sheet[:-4] + ".png", sheet], check=True)

if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
