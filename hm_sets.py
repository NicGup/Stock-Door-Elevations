"""Hollow metal 3068 / 3070 / 3080 elevation sets, built from the stock lite kit list.

Rules (from Nic, Nov 28 2026):
- Cutout = lite kit exposed glass + 2" (kit frame shows 1" each side).
- Bottom of exposed glass at 43" AFF; undercut 3/4", so the cutout bottom
  sits 43 - 3/4 - 1 = 41-1/4" above the bottom of the door.
- 6x27, 7x22, 8x32 and 5x35 cutouts are located with a 6" lock stile; every
  other lite and both louvers are centered.
- 12x12 (10x10 kit) cutout is located 11" / 15" / 27" from the top on 3068 / 3070 / 3080.
- Lites with exposed glass at 43" AFF get an -ADA suffix; 4x25 and 5x20 also have a
  non-ADA version (DLF standard lite location) at 6-7/8" / 10-1/2" / 22-1/2" top rail (3068 / 3070 / 3080).
- 3x33, 22x30 and 22x32 are left off the 3068 sheet; 22x28 is left off the 3080 sheet.
- Louvers match the wood elevations (24x24 at 8-3/4" bottom rail,
  24x18 at 14-3/4" bottom rail).
- Glass-only line items (Glass.TG / Glass.FR / Glass.Tape) are not elevations.
"""
UNDERCUT = 0.75
FRAME = 1.0                       # kit frame per side
GLASS_AFF = 43.0
CUT_BOTTOM = GLASS_AFF - UNDERCUT - FRAME   # 41.25" from bottom of door
RED = "#c0392b"


def _f(x):
    whole = int(x + 1e-9); n = round((x - whole) * 16)
    if n == 16: whole += 1; n = 0
    from math import gcd
    f = "" if n == 0 else f"{n // gcd(n, 16)}/{16 // gcd(n, 16)}"
    return f'{whole}"' if not f else (f'{f}"' if whole == 0 else f'{whole}-{f}"')


# (code suffix, name, exposed w, exposed h, lock stile or None, QB kit items)
KITS = [
    ("NL-4x25", "Narrow Lite", 4, 25, 6, "LiteKit.TG.4x25 / LiteKit.FR.4x25"),
    ("NL-5x20", "Narrow Lite", 5, 20, 6, "LiteKit.TG.5x20 / LiteKit.FR.5x20"),
    ("NL-6x30", "Narrow Lite", 6, 30, 6, "LiteKit.TG.6x30 / LiteKit.FR.6x30"),
    ("NL-3x33", "Narrow Lite", 3, 33, 6, "LiteKit.FR.3x33"),
    ("V", "Vision Lite", 10, 10, None, "LiteKit.TG.10x10"),
    ("HG-22x28", "Half Glass", 22, 28, None, "LiteKit.TG.22x28"),
    ("HG-22x30", "Half Glass", 22, 30, None, "LiteKit.TG.22x30"),
    ("HG-22x32", "Half Glass", 22, 32, None, "LiteKit.TG.22x32 / Litekit.22x32 (no glass)"),
]
FG = ("FG", "Full Glass", 22, 58, "Litekit.22x58 (no glass)")
FG_TOP = {80: 7.875, 84: 7.875, 96: 14.875}   # 22x58 can't reach 43" AFF on any of these heights
# 12x12 vision lite cutout is located from the top rather than at 43" AFF
V_TOP = {80: 11.0, 84: 15.0, 96: 27.0}
# extra non-ADA location (top rail to cutout) drawn alongside the 43" AFF version
EXTRA_TOP = {"NL-4x25": {80: 6.875, 84: 10.5, 96: 22.5},
             "NL-5x20": {80: 6.875, 84: 10.5, 96: 22.5},
             "HG-22x28": {80: 7.0},
             "HG-22x30": {80: 7.0, 84: 7.0},
             "HG-22x32": {96: 14.875}}
# extra locations above that are not the DLF standard (no DLF note)
NOT_DLF = {("HG-22x32", 96), ("HG-22x30", 80)}
# draw the 43" AFF (-ADA) version before the extra location
ADA_FIRST = {("HG-22x32", 96)}
# marked "Not ADA compliant" at Nic's direction even though glass is under 43" AFF
FORCE_NOT_ADA = {("HG-22x30", 80)}
# kits left off a door size
SKIP = {80: {"NL-3x33", "HG-22x32"}, 96: {"HG-22x28"}}
# -ADA versions left off a door size (the non-ADA version stays)
SKIP_ADA = {80: {"NL-5x20", "HG-22x30"}, 84: {"NL-5x20", "HG-22x28"}, 96: {"NL-5x20", "HG-22x30"}}


def build(nominal):
    net = nominal - 0.875
    t = {80: "HM-68", 84: "HM-70", 96: "HM-80"}[nominal]
    rows = [(f"{t}F", "Flush", nominal, [])]
    for suf, name, ew, eh, lock, kit in KITS:
        if suf in SKIP.get(nominal, ()):
            continue
        cw, ch = ew + 2 * FRAME, eh + 2 * FRAME
        tops = []
        dlf_top = EXTRA_TOP.get(suf, {}).get(nominal)
        if dlf_top is not None:                  # non-ADA (DLF standard) location, listed first
            tops.append(dlf_top)
        tops.append(V_TOP[nominal] if suf == "V" else net - CUT_BOTTOM - ch)
        if (suf, nominal) in ADA_FIRST:
            tops.reverse()
        for top in tops:
            aff = UNDERCUT + (net - top - ch) + FRAME
            op = dict(kind="lite", w=cw, h=ch, top=top, frame=FRAME, stiles=lock is None)
            if lock is not None:
                op["lock"] = lock
            at43 = abs(aff - GLASS_AFF) < 1e-9
            if at43 and suf in SKIP_ADA.get(nominal, ()):
                continue
            notes = [f"* Lite kit: {kit}"]
            ada_ok = aff <= GLASS_AFF + 1e-9 and (suf, nominal) not in FORCE_NOT_ADA
            notes += (["* ADA compliant"] if ada_ok else [("* Not ADA compliant", RED)])
            notes.append(f'* Exposed glass {_f(aff)} above finish floor')
            if dlf_top is not None and abs(top - dlf_top) < 1e-9 and (suf, nominal) not in NOT_DLF:
                notes.append("* DLF standard lite location")
            if top < 4:
                notes.append((f"* Top rail only {_f(top)} - verify with door manufacturer", RED))
            rows.append((f"{t}{suf}{'-ADA' if at43 else ''}", name, nominal, [op], notes))
    suf, name, ew, eh, kit = FG
    cw, ch = ew + 2 * FRAME, eh + 2 * FRAME
    aff = UNDERCUT + (net - FG_TOP[nominal] - ch) + FRAME
    rows.append((f"{t}{suf}", name, nominal,
                 [dict(kind="lite", w=cw, h=ch, top=FG_TOP[nominal], frame=FRAME, stiles=True)],
                 [f"* Lite kit: {kit}", f"* Exposed glass {_f(aff)} above finish floor"]))
    rows += [
        (f"{t}L", "Bottom Louver", nominal, [dict(kind="louver", w=24, h=24, bottom=8.75, stiles=True)],
         ["* Louver: LVR.24x24.GRY (L-700 RX Gray)"]),
        (f"{t}L-Alt", "Bottom Louver", nominal, [dict(kind="louver", w=24, h=18, bottom=14.75, stiles=True)],
         ["* Louver: LVR.24x18.GRY (L-700 RX Gray)"]),
    ]
    return rows


HM68, HM70, HM80 = build(80), build(84), build(96)
