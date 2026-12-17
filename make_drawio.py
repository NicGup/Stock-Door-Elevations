"""Export each stock door elevation as its own draw.io (diagrams.net) XML file.

Only the dimensioned door is drawn (no code / notes block). Every door is drawn
with a 5/8" undercut, labelled 5/8" U/C* with "*Unless noted".

File / page title: <material> <size> <elevation>[size if repeated] [Non-ADA]
    e.g. "HM 3068 NL4x25 Non-ADA", "WD 3070 HG24x30 Non-ADA", "WD 3080 V"

    python3 make_drawio.py <out_dir> [--preview] [--pdf <pdf_dir>] [--png <png_dir>]   (PDF/PNG need rsvg-convert)
"""
import os, sys, math, re, subprocess
from xml.sax.saxutils import escape
from make_elevations import WOOD, frac, ft, NET_W, TOP_CLR, MAT
from sets_3068_3080 import WOOD68, WOOD80
from hm_sets import HM68, HM70, HM80

S = 6.0            # px per inch
GAP_MIN = 9
UC = 0.625         # undercut as drawn, every door
PAD_L, PAD_T = 120, 90
FONT = "Helvetica"


def ada_ok(row):
    notes = row[4] if len(row) > 4 else []
    flat = []
    for n in notes:
        if isinstance(n, str): flat.append(n)
        elif isinstance(n, tuple): flat.append(n[0])
        else: flat += [s for line in n for s, _ in line] if n and isinstance(n[0], list) else [s for s, _ in n]
    return not any("Not ADA" in t for t in flat)


def abbrev(code):
    tail = re.sub(r"^(WD|HM)-(\d\d)?", "", code)
    m = re.match(r"(NL|HG|FG|CO|F|V|L)", tail)
    return m.group(1)


def size_tag(row, mat):
    code, _, _, ops = row[:4]
    m = re.search(r"(\d+)[xX](\d+)", code)
    if m and mat == "HM":
        return f"{m.group(1)}x{m.group(2)}"
    o = ops[0]
    w, h = o["w"], o["h"]
    if o["kind"] == "louver":
        return f"{int(w)}x{int(h)}"
    return f"{int(w + 1e-9)}x{int(h + 1e-9)}"   # wood: cutout rounded down (matches 6X21, 5X26, 7x31)


def titles(rows, mat, size):
    ab = [abbrev(r[0]) for r in rows]
    out = []
    for r, a in zip(rows, ab):
        t = f"{mat} {size} {a}"
        if ab.count(a) > 1:
            t += size_tag(r, mat)
        if not ada_ok(r):
            t += " Non-ADA"
        out.append(t)
    assert len(set(out)) == len(out), out
    return out


class D:
    """Collects primitives; writes draw.io XML and an SVG preview."""
    def __init__(self):
        self.items = []

    def rect(self, x, y, w, h, fill="none", stroke="#222222", sw=1.0, dashed=False, rounded=False):
        self.items.append(("rect", x, y, w, h, fill, stroke, sw, dashed, rounded))

    def ellipse(self, cx, cy, r, fill):
        self.items.append(("ell", cx, cy, r, fill))

    def line(self, x1, y1, x2, y2, stroke="#333333", sw=1.0, start=False, end=False):
        self.items.append(("line", x1, y1, x2, y2, stroke, sw, start, end))

    def text(self, x, y, s, size=11, anchor="middle", color="#222222", rot=0, bold=False):
        # (x, y) = anchor point on the baseline-ish centre line
        self.items.append(("text", x, y, s, size, anchor, color, rot, bold))

    # ---- draw.io -------------------------------------------------------
    def drawio(self, title):
        cells, n = [], [2]

        def nid():
            n[0] += 1
            return f"c{n[0]}"
        for it in self.items:
            k = it[0]
            if k == "rect":
                _, x, y, w, h, fill, stroke, sw, dashed, rounded = it
                st = (f"rounded={1 if rounded else 0};arcSize=50;whiteSpace=wrap;html=1;fillColor={fill};"
                      f"strokeColor={stroke};strokeWidth={sw};{'dashed=1;dashPattern=6 4;' if dashed else ''}")
                cells.append(f'<mxCell id="{nid()}" value="" style="{st}" vertex="1" parent="1">'
                             f'<mxGeometry x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" as="geometry"/></mxCell>')
            elif k == "ell":
                _, cx, cy, r, fill = it
                cells.append(f'<mxCell id="{nid()}" value="" style="ellipse;html=1;fillColor={fill};strokeColor=none;" '
                             f'vertex="1" parent="1"><mxGeometry x="{cx-r:.2f}" y="{cy-r:.2f}" width="{2*r}" height="{2*r}" as="geometry"/></mxCell>')
            elif k == "line":
                _, x1, y1, x2, y2, stroke, sw, start, end = it
                st = (f"html=1;rounded=0;strokeColor={stroke};strokeWidth={sw};"
                      f"startArrow={'open' if start else 'none'};endArrow={'open' if end else 'none'};"
                      f"startSize=6;endSize=6;endFill=0;startFill=0;")
                cells.append(f'<mxCell id="{nid()}" value="" style="{st}" edge="1" parent="1">'
                             f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1:.2f}" y="{y1:.2f}" as="sourcePoint"/>'
                             f'<mxPoint x="{x2:.2f}" y="{y2:.2f}" as="targetPoint"/></mxGeometry></mxCell>')
            else:
                _, x, y, s, size, anchor, color, rot, bold = it
                w = max(12, len(s) * size * 0.62 + 6); h = size + 6
                align = {"middle": "center", "start": "left", "end": "right"}[anchor]
                if rot:      # centred on (x, y), rotated
                    gx, gy = x - w / 2, y - h / 2
                else:
                    gx = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
                    gy = y - size
                st = (f"text;html=1;align={align};verticalAlign=middle;fontFamily={FONT};fontSize={size};"
                      f"fontColor={color};{'fontStyle=1;' if bold else ''}{f'rotation={rot};' if rot else ''}"
                      f"spacing=0;resizable=1;")
                cells.append(f'<mxCell id="{nid()}" value="{escape(s, {chr(34): "&quot;"})}" style="{st}" vertex="1" parent="1">'
                             f'<mxGeometry x="{gx:.2f}" y="{gy:.2f}" width="{w:.2f}" height="{h:.2f}" as="geometry"/></mxCell>')
        body = "".join(cells)
        t = escape(title, {'"': "&quot;"})
        return (f'<mxfile host="app.diagrams.net" type="device">'
                f'<diagram id="door" name="{t}"><mxGraphModel dx="800" dy="900" grid="0" gridSize="10" guides="1" '
                f'tooltips="1" connect="0" arrows="1" fold="1" page="1" pageScale="1" pageWidth="560" pageHeight="760" '
                f'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel>'
                f'</diagram></mxfile>\n')

    # ---- SVG preview (same primitives, to check geometry) ----------------
    def svg(self, W, H):
        p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#fff"/>',
             '<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             '<path d="M0,2 L10,5 L0,8" fill="none" stroke="#333"/></marker></defs>']
        for it in self.items:
            k = it[0]
            if k == "rect":
                _, x, y, w, h, fill, stroke, sw, dashed, rounded = it
                p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(w,h)/2 if rounded else 0}" fill="{fill}" '
                         f'stroke="{stroke}" stroke-width="{sw}" {"stroke-dasharray=\"6 4\"" if dashed else ""}/>')
            elif k == "ell":
                _, cx, cy, r, fill = it
                p.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')
            elif k == "line":
                _, x1, y1, x2, y2, stroke, sw, start, end = it
                p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" '
                         f'{"marker-start=\"url(#a)\"" if start else ""} {"marker-end=\"url(#a)\"" if end else ""}/>')
            else:
                _, x, y, s, size, anchor, color, rot, bold = it
                yy = y + size * 0.35 if rot else y - 2
                tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
                p.append(f'<text x="{x}" y="{yy}" font-family="DejaVu Sans" font-size="{size}" fill="{color}" '
                         f'text-anchor="{anchor}" {"font-weight=\"bold\"" if bold else ""}{tr}>{escape(s)}</text>')
        p.append("</svg>")
        return "\n".join(p)


def dim_h(d, x1, x2, y, text, ext_from=None):
    if ext_from is not None:
        for x in (x1, x2):
            d.line(x, ext_from, x, y + (5 if y > ext_from else -5), "#999999", .8)
    d.line(x1, y, x2, y, start=True, end=True)
    d.text((x1 + x2) / 2, y - 4, text)


def dim_v(d, y1, y2, x, text, ext_from=None, side="left", small=False):
    if ext_from is not None:
        for y in (y1, y2):
            d.line(ext_from, y, x + (-5 if side == "left" else 5), y, "#999999", .8)
    if small:
        d.line(x, y1 - 16, x, y1, end=True)
        d.line(x, y2 + 16, x, y2, end=True)
        d.text(x + (8 if side == "right" else -8), y1 - 4, text, anchor="start" if side == "right" else "end")
        return
    d.line(x, y1, x, y2, start=True, end=True)
    if side == "right" and abs(y2 - y1) < len(text) * 6.5 + 10:
        d.text(x + 6, (y1 + y2) / 2 + 5, text, anchor="start")
        return
    tx = x - 8 if side == "left" else x + 8
    d.text(tx, (y1 + y2) / 2, text, rot=-90)


def door(row, mat):
    code, name, nominal_h, openings = row[:4]
    m = MAT[mat]; wood = mat == "WD"
    w, h, uc, bead = NET_W, nominal_h - m["undersize"], UC, m["bead"]
    dw, dh = w * S, h * S
    x0, y0 = PAD_L, PAD_T
    floor = y0 + dh + max(uc * S, GAP_MIN)
    W, H = int(PAD_L + dw + 260), int(floor + 80)
    d = D()
    # head + floor lines with hatch ticks
    head = y0 - max(TOP_CLR * S, GAP_MIN)
    for yl, sgn in ((head, -1), (floor, 1)):
        xx = x0 - 70
        while xx < x0 + dw + 70:
            d.line(xx, yl + (10 if sgn > 0 else 0), xx + 10, yl + (0 if sgn > 0 else -10), "#999999", .8)
            xx += 10
        d.line(x0 - 70, yl, x0 + dw + 70, yl, "#222222", 1.6)
    d.text(x0 + dw + 70, floor + 24, "FINISH FLOOR", 10, "end", "#555555")
    d.rect(x0, y0, dw, dh, "#f3e6cf" if wood else "#e9ecef", "#222222", 2.2)
    if not wood:
        for gx in (x0 + 3, x0 + dw - 3):
            d.line(gx, y0, gx, y0 + dh, "#999999", .8)
    hinge_pts = [5, 5 + (h - 15) / 2, h - 10] if nominal_h <= 90 else [5, 29, 53, h - 10]
    for hy in hinge_pts:
        d.rect(x0 - 4, y0 + hy * S, 5, 4.5 * S, "#666666", "none", 0)
    d.text(x0 + 6, y0 + dh - 6, "HINGE", 10, "start", "#555555")
    d.text(x0 + dw - 6, y0 + dh - 6, "LOCK", 10, "end", "#555555")

    dim_h(d, x0, x0 + dw, floor + 45, f"NET {frac(w)}", ext_from=floor + 2)
    dim_v(d, y0, y0 + dh, x0 - 50, f"NET {frac(h)}  ({ft(h)})", ext_from=x0 - 2)
    dim_v(d, y0 + dh, floor, x0 - 22, f'{frac(uc)} U/C*', ext_from=x0 - 2, small=True)
    dim_v(d, head, y0, x0 - 22, f"{frac(TOP_CLR)} TOP", small=True)
    d.text(x0 - 70, floor + 24, "*Unless noted", 10, "start", "#555555")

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
            fb = o.get("frame", bead)
            b = fb * S
            d.rect(ox, oy, rw, rh, "#d4b27e" if wood else "#9aa0a6", "#222222", .8)
            d.rect(ox + b, oy + b, rw - 2 * b, rh - 2 * b, "#dcebf7", "#222222", .8)
            d.rect(ox, oy, rw, rh, "none", "#222222", 1.6)
            vis_bottom = h - top - oh + fb
            gy = y0 + dh - vis_bottom * S
            dim_v(d, gy, floor, rx + 80, f"{frac(uc + vis_bottom)} AFF to glass", ext_from=ox + rw, side="right")
            cap = "CUTOUT"
        elif kind == "louver":
            d.rect(ox, oy, rw, rh, "#ffffff", "#222222", 1.6)
            yy = oy + 6
            while yy < oy + rh - 3:
                d.line(ox + 4, yy, ox + rw - 4, yy, "#555555", 1)
                yy += 7
            cap = "LOUVER"
            dim_v(d, oy + rh, y0 + dh, rx + 40, frac(h - top - oh), ext_from=ox + rw, side="right")
        else:
            d.rect(ox, oy, rw, rh, "#ffffff", "#c0392b", 1.6, dashed=True)
            cap = "CUTOUT"
        wtxt, htxt = ("VARIES", "VARIES") if o.get("varies") else (frac(ow), frac(oh))
        dim_v(d, oy, oy + rh, rx, htxt, ext_from=ox + rw + 2, side="right")
        if kind != "louver" and not o.get("no_rails"):
            dim_v(d, y0, oy, rx + 40, frac(top), ext_from=x0 + dw + 2, side="right")
            dim_v(d, oy + rh, y0 + dh, rx + 40, frac(h - top - oh), ext_from=x0 + dw + 2, side="right")
        dim_h(d, ox, ox + rw, y0 - 26, wtxt, ext_from=oy - 2)
        if o.get("stiles"):
            dim_h(d, x0, ox, y0 - 26, frac((ox - x0) / S), ext_from=y0 - 2)
            dim_h(d, ox + rw, x0 + dw, y0 - 26, frac((x0 + dw - ox - rw) / S), ext_from=y0 - 2)
            d.text(x0 + (ox - x0) / 2, y0 - 44, "HINGE STILE", 10, color="#555555")
            d.text(ox + rw + (x0 + dw - ox - rw) / 2, y0 - 44, "LOCK STILE", 10, color="#555555")
        if lock is not None:
            dim_h(d, ox + rw, x0 + dw, y0 - 50, frac(lock), ext_from=y0 - 2)
        d.text(ox + rw / 2, oy + rh + 15, cap, 10, color="#555555")

    # lever
    ly, lx = y0 + dh - (38 - uc) * S, x0 + dw - 2.75 * S
    d.rect(lx - 26, ly - 3, 26, 6, "#666666", "none", 0, rounded=True)
    d.ellipse(lx, ly, 6, "#666666")
    return d, W, H


def main(out, preview, pdf_dir=None, png_dir=None):
    sets = [("WD", "3068", WOOD68), ("WD", "3070", WOOD), ("WD", "3080", WOOD80),
            ("HM", "3068", HM68), ("HM", "3070", HM70), ("HM", "3080", HM80)]
    os.makedirs(out, exist_ok=True)
    made = []
    for mat, size, rows in sets:
        for row, title in zip(rows, titles(rows, mat, size)):
            d, W, H = door(row, mat)
            fn = os.path.join(out, f"{title}.xml")
            open(fn, "w").write(d.drawio(title))
            if preview or pdf_dir or png_dir:
                sp = os.path.join("/tmp", title + ".svg")
                open(sp, "w").write(d.svg(W, H))
                if preview:
                    os.makedirs(os.path.join(out, "_preview"), exist_ok=True)
                    open(os.path.join(out, "_preview", title + ".svg"), "w").write(d.svg(W, H))
                if png_dir:
                    os.makedirs(png_dir, exist_ok=True)
                    subprocess.run(["rsvg-convert", "-z", "2.5", "-b", "white", "-o", os.path.join(png_dir, title + ".png"), sp], check=True)
                if pdf_dir:
                    os.makedirs(pdf_dir, exist_ok=True)
                    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", os.path.join(pdf_dir, title + ".pdf"), sp], check=True)
            made.append((title, row[0]))
    for t, c in made:
        print(f"{t:32s} <- {c}")
    print(len(made), "files")


if __name__ == "__main__":
    pdf = sys.argv[sys.argv.index("--pdf") + 1] if "--pdf" in sys.argv else None
    png = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
    main(sys.argv[1], "--preview" in sys.argv, pdf, png)
