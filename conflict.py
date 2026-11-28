"""Lite-to-lock check, ported from Masonite's Lite/Lock Calculator (Elev Conflict Tool).

All inputs are decimal inches. The lock centerline is held at the same height
above the floor as the 3070 tool (43.5625" down from the top of an 83.25" door,
i.e. 39.6875" up from the door bottom), so it moves with the door height.
"""
import math

NET_W = 35.75
LOCK_FROM_BOTTOM = 83.25 - 43.5625        # 39.6875  (161 / cylindrical centerline)
MORT_DROP = 0.375                          # mortise (86) centerline sits 3/8" lower:
                                           # 6/8: 39-9/16 vs 39-15/16, 8/0: 55-9/16 vs 55-15/16 from top
CYL = dict(backset=2.75, dia=2.125)        # "Cylindrical Lock (Generic)" = 161 prep
MORT = dict(body_h=6.625, body_d=4.75)     # "Mortise Lock (Generic)"     = 86 prep
MIN_B = {"particleboard": 3.25, "mineral": 3.25, "sclc": 1.0625}


def lock_cl(net_h, prep):
    """Lock centerline measured down from the top of the door."""
    return net_h - LOCK_FROM_BOTTOM + (MORT_DROP if prep == "86" else 0)


def _setup(net_h, w, h, top, lock, prep="161"):
    H = lock_cl(net_h, prep)
    S = (NET_W - w) / 2 if lock is None else lock   # lock stile
    btm = net_h - H
    return H, S, btm, top, h


def lite_to_lock_161(net_h, w, h, top, lock=None):
    H, S, btm, Q, O = _setup(net_h, w, h, top, lock)
    I, J = CYL["backset"], CYL["dia"]
    L = None
    if H - J / 2 > Q + O:
        if S > I + J / 2:
            L = math.hypot(H - J / 2 - Q - O, S - I - J / 2)
        else:
            L = H - J / 2 - Q - O
    if H - J / 2 < Q + O and O < btm:
        L = S - I - J / 2 if S > I + J / 2 else "Fail"
    if H - J / 2 < Q + O and O > btm:
        L = S - I - J / 2
    return L


def lite_to_lock_86(net_h, w, h, top, lock=None):
    H, S, btm, Q, O = _setup(net_h, w, h, top, lock, "86")
    K, Lb = MORT["body_h"], MORT["body_d"]
    L = None
    if H + K / 2 > Q + O:
        L = math.hypot(H - K / 2 - Q - O, S - Lb) if S > Lb else H - K / 2 - Q - O
    if H + K / 2 < Q + O and O < btm:
        L = S - Lb if S > Lb else "Fail"
    if H + K / 2 > Q + O and O > btm:
        L = S - Lb
    if L is None and H + K / 2 < Q + O and O > btm:
        # Tool leaves this case blank (lite runs past the whole lock body);
        # the clearance is then horizontal: lock stile less lockbody depth.
        L = S - Lb
    return L


def passes(L, core):
    return isinstance(L, (int, float)) and L >= MIN_B[core] - 1e-9


if __name__ == "__main__":
    # sanity checks against values the tool produced / the user confirmed for 3070
    print("WD-70HG-ADA 161", lite_to_lock_161(83.25, 23.125, 31.125, 10.125))   # 2.795
    print("24x30 TR8   161", lite_to_lock_161(83.25, 24, 30, 8))                 # 4.9501
    print("WD-70HG-ADA  86", lite_to_lock_86(83.25, 23.125, 31.125, 10.125))
    print("WD-70HG      86", lite_to_lock_86(83.25, 24, 30, 7.125))
    print("FW 86&161    86", lite_to_lock_86(83.25, 19.5, 33.125, 8.125))
    print("FW 161 only  86", lite_to_lock_86(83.25, 22.125, 34.4375, 6.8125))
    print("NL-6X21      86", lite_to_lock_86(83.25, 6.125, 21.125, 12.125, 6))
    print("NL-5X26      86", lite_to_lock_86(83.25, 5.125, 26.125, 12.125, 7))
    print("NL-7x31-ADA  86", lite_to_lock_86(83.25, 7.125, 31.125, 10.125, 8))
    print("WD-70FG  161/86", lite_to_lock_161(83.25, 24, 66, 7), lite_to_lock_86(83.25, 24, 66, 7))
