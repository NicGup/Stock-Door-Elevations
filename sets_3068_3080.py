"""3068 and 3080 wood elevation sets, built from Cleary stock cutouts.

Each lite elevation is checked with the ported Elev Conflict Tool (conflict.py)
for 86 (mortise) and 161 (cylindrical) prep; warranty, ADA and Cleary notes are
generated from the results so they can't drift from the geometry.
"""
from conflict import lite_to_lock_161, lite_to_lock_86, passes

RED = "#c0392b"
UNDERCUT, BEAD = 0.625, 0.375

# Cleary stock cutouts -> stock glass size (from Cleary's list)
CLEARY = {
    (4.125, 34.125): "4 x 34", (5.125, 20.125): "5 x 20", (5.125, 26.125): "5 x 26",
    (6.125, 21.125): "6 x 21", (7.125, 31.125): "7 x 31", (11.125, 11.125): "11 x 11",
    (17.125, 23.125): "17 x 23", (19, 62): "18-7/8 x 61-7/8", (21, 62): "20-7/8 x 61-7/8",
    (23.125, 23.125): "23 x 23", (23.125, 29.125): "23 x 29", (23.125, 31.125): "23 x 31",
    (23.125, 35.125): "23 x 35", (23.125, 59.125): "23 x 59", (24, 24): "23-7/8 x 23-7/8",
    (24, 30): "23-7/8 x 29-7/8", (24, 36): "23-7/8 x 35-7/8", (24, 62): "23-7/8 x 61-7/8",
    (24.125, 30.125): "24 x 30", (24.125, 36.125): "24 x 36", (23.125, 63.125): "23 x 63",
    (23.125, 65.125): "23 x 65", (24, 66): "23-7/8 x 65-7/8", (24, 78): "23-7/8 x 77-7/8",
}

CORE_TEXT = {"particleboard": ("Particleboard core", "complies", "does not comply"),
             "pb_mineral": ("Particleboard & mineral core", "comply", "do not comply"),
             "sclc": ("Structural composite lumber core", "complies", "does not comply")}
CHECK_CORE = {"particleboard": "particleboard", "pb_mineral": "particleboard", "sclc": "sclc"}


def _frac(x):
    whole = int(x + 1e-9); n = round((x - whole) * 16)
    if n == 16: whole += 1; n = 0
    from math import gcd
    f = "" if n == 0 else f"{n // gcd(n, 16)}/{16 // gcd(n, 16)}"
    return f'{whole}"' if not f else (f'{f}"' if whole == 0 else f'{whole}-{f}"')


def lite(net_h, code, name, w, h, *, top=None, bottom=None, lock=None, core="particleboard",
         title=None, check_log=None):
    """Build an elevation row for one lite; top or bottom rail sets the location."""
    if top is None:
        top = net_h - bottom - h
    op = dict(kind="lite", w=w, h=h, top=top, stiles=lock is None)
    if lock is not None:
        op["lock"] = lock
    l161 = lite_to_lock_161(net_h, w, h, top, lock)
    l86 = lite_to_lock_86(net_h, w, h, top, lock)
    ck = CHECK_CORE[core]
    p161, p86 = passes(l161, ck), passes(l86, ck)
    subj, ok, nok = CORE_TEXT[core]
    if p161 and p86:
        warranty = f"* {subj} {ok} with factory warranty for 86 & 161 preps"
    elif p161:
        warranty = [[(f"* {subj} {ok} with factory warranty", None)],
                    [("with 161 prep, ", None), ("but not 86 prep", RED)]]
    elif p86:
        warranty = [[(f"* {subj} {ok} with factory warranty", None)],
                    [("with 86 prep, ", None), ("but not 161 prep", RED)]]
    else:
        warranty = (f"* {subj} {nok} with factory warranty with 86 or 161 prep", RED)
    aff = UNDERCUT + (net_h - top - h) + BEAD
    ada = (["* ADA compliant", f'* Visible lite {_frac(aff)} above finish floor']
           if aff <= 43 + 1e-9 else [("* Not ADA compliant", RED)])
    glass = CLEARY.get((w, h))
    cleary = (f"* Stock Cleary glass size ({glass})" if glass
              else ("* Not a stock Cleary glass size", RED))
    notes = (warranty if isinstance(warranty, list) else [warranty]) + [cleary] + ada
    if check_log is not None:
        check_log.append(dict(code=code, title=title or code, net_h=net_h, w=w, h=h, top=top,
                              lock=lock, l161=l161, l86=l86, p161=p161, p86=p86, aff=aff,
                              core=ck, glass=glass))
    row = (code, name, int(round(net_h + 0.75)), [op], notes)
    return row + ((title,) if title else ())


def build(nominal, log):
    net = nominal - 0.75
    t = {80: "WD-68", 96: "WD-80"}[nominal]
    rows = [(f"{t}F", "Flush", nominal, [])]
    if nominal == 80:
        rows += [
            lite(net, f"{t}NL-6X21", "Narrow Lite", 6.125, 21.125, top=12.125, lock=6, core="pb_mineral", check_log=log),
            # 12-1/8" top rail fails both preps on a 6/8 door; 7-1/8" passes both
            lite(net, f"{t}NL-5X26", "Narrow Lite", 5.125, 26.125, top=7.125, lock=7, core="pb_mineral", check_log=log),
            lite(net, f"{t}NL-7x31-ADA", "Narrow Lite", 7.125, 31.125, bottom=42, lock=8, core="pb_mineral", check_log=log),
            lite(net, f"{t}V", "Vision Lite", 11.125, 11.125, top=16, check_log=log),
            lite(net, f"{t}HG", "Half Glass", 23.125, 29.125, top=6.3125, check_log=log),
            lite(net, f"{t}HG-ADA", "Half Glass ADA", 23.125, 29.125, bottom=42, check_log=log),
            # non-stock: widest cutout at 43" AFF / 8-1/8" top rail that clears 3-1/4" for 86 and 161
            lite(net, f"{t}HG-ADA-FW", 'Half Glass ADA  -  19-3/4" x 29-1/4" cutout', 19.75, 29.25, top=8,
                 title=f"{t}HG-ADA FW 86 & 161", check_log=log),
            lite(net, f"{t}FG", "FG / SCLC (Full Glass)", 24, 62, top=7, core="sclc", check_log=log),
            lite(net, f"{t}FG-Alt", "FG / SCLC (Full Glass)", 23.125, 59.125, top=7, core="sclc", check_log=log),
        ]
    else:
        rows += [
            lite(net, f"{t}NL-6X21", "Narrow Lite", 6.125, 21.125, top=12.125 + 12, lock=6, core="pb_mineral", check_log=log),
            lite(net, f"{t}NL-5X26", "Narrow Lite", 5.125, 26.125, top=12.125 + 12, lock=7, core="pb_mineral", check_log=log),
            lite(net, f"{t}NL-7x31-ADA", "Narrow Lite", 7.125, 31.125, bottom=42, lock=8, core="pb_mineral", check_log=log),
            lite(net, f"{t}V", "Vision Lite", 11.125, 11.125, top=16 + 12, check_log=log),
            lite(net, f"{t}HG", "Half Glass", 24.125, 36.125, top=13.125, check_log=log),
            lite(net, f"{t}HG-ADA", "Half Glass ADA", 23.125, 35.125, bottom=42, check_log=log),
            lite(net, f"{t}HG-ADA-FW", 'Half Glass ADA  -  17-1/8" x 23-1/8" cutout', 17.125, 23.125, bottom=42,
                 title=f"{t}HG-ADA FW 86 & 161", check_log=log),
            lite(net, f"{t}HG-ADA-FW-ALT", 'Half Glass ADA  -  19-1/2" x 33-1/8" cutout', 19.5, 33.125, top=20.125,
                 title=f"{t}HG-ADA FW 86 & 161 ALT", check_log=log),
            lite(net, f"{t}FG", "FG / SCLC (Full Glass)", 24, 78, top=7, core="sclc", check_log=log),
            lite(net, f"{t}FG-Alt", "FG / SCLC (Full Glass)", 24, 66, bottom=14.25, core="sclc", check_log=log),
        ]
    rows += [
        (f"{t}L", "Bottom Louver", nominal, [dict(kind="louver", w=24, h=24, bottom=8.75, stiles=True)]),
        (f"{t}L-Alt", "Bottom Louver", nominal, [dict(kind="louver", w=24, h=18, bottom=14.75, stiles=True)]),
        (f"{t}CO", "Cutout Only (no kit)", nominal,
         [dict(kind="cutout", w=22, h=62 if nominal == 96 else 58, top=10, varies=True, no_rails=True)]),
    ]
    return rows


CHECKS = []
WOOD68 = build(80, CHECKS)
WOOD80 = build(96, CHECKS)
