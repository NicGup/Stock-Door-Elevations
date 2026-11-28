"""Fill the Masonite Lite/Lock Calculator (Elev Conflict Tool) for each lite elevation.

usage: python3 fill_conflict_tool.py TOOL.pdf OUTDIR
Writes one PDF per elevation per prep (161 = Cylindrical Lock (Generic),
86 = Mortise Lock (Generic)) with inputs and the tool's computed fields set.
"""
import os, re, sys
import pypdf
from pypdf.generic import NameObject, TextStringObject, BooleanObject
from conflict import lock_cl, CYL, MORT, NET_W
from sets_3068_3080 import CHECKS

TYPE = {"particleboard": "Non Rated Particle Core", "sclc": "Non Rated Composite Lumber"}


def g(v):
    return "" if v is None else (f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v))


def fill(tool, c, prep, out):
    nominal = round(c["net_h"] + 0.75)
    net, w, h, top = c["net_h"], c["w"], c["h"], c["top"]
    H = lock_cl(net, prep)
    centered = c["lock"] is None
    S = (NET_W - w) / 2 if centered else c["lock"]
    L1 = c["l161"] if prep == "161" else c["l86"]
    ok = c["p161"] if prep == "161" else c["p86"]
    vals = {
        "Customer Name": "Stock Elevations", "Job Name": c["title"], "PO No": "NA",
        "Item or Door No": f'{c["title"]} - {prep} prep',
        "Type": TYPE[c["core"]], "A": "36", "B": g(float(nominal)), "C": ".25", "D": ".125", "E": ".625",
        "F": g(NET_W), "G": g(net), "H": g(H), "I": g(CYL["backset"]),
        "M": g(w), "O": g(h), "Q": g(top), "S": g(S), "K1": g(S), "A1": g(NET_W - S - w),
        "G1": g(w), "G2": g(w), "C1": g(h), "C3": g(h), "H1": g(w * h), "H2": g(w * h),
        "B1": g(top), "B5": g(top), "F1": g(net - h - top), "F2": g(net - h - top),
        "Btm": g(net - H), "L1": f"{L1:.4f}" if isinstance(L1, float) else str(L1), "LLL": g(L1),
    }
    if prep == "161":
        vals.update({"Lock": "Cylindrical Lock (Generic)", "J": g(CYL["dia"]), "K": "", "L": ""})
    else:
        vals.update({"Lock": "Mortise Lock (Generic)", "J": "", "K": g(MORT["body_h"]), "L": g(MORT["body_d"])})
    r = pypdf.PdfReader(tool)
    wr = pypdf.PdfWriter(clone_from=r)
    for a in wr.pages[0]["/Annots"]:
        a = a.get_object()
        if a.get("/T") == "L1":     # red only when the result fails, like the tool
            col = "0 0 0 rg" if ok else "1 0 0 rg"
            a[NameObject("/DA")] = TextStringObject(re.sub(r"[\d.]+ [\d.]+ [\d.]+ rg|[\d.]+ g", col, str(a["/DA"])))
        if a.get("/T") == "Centered":
            st = "/True" if centered else "/Off"
            a[NameObject("/V")] = NameObject(st); a[NameObject("/AS")] = NameObject(st)
    wr.update_page_form_field_values(wr.pages[0], vals, auto_regenerate=False)
    wr._root_object["/AcroForm"][NameObject("/NeedAppearances")] = BooleanObject(True)
    fn = os.path.join(out, f'{c["code"]}_{prep}.pdf')
    with open(fn, "wb") as f:
        wr.write(f)
    return fn


if __name__ == "__main__":
    tool, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for c in CHECKS:
        for prep in ("161", "86"):
            fill(tool, c, prep, out)
    print(len(CHECKS) * 2, "PDFs")
