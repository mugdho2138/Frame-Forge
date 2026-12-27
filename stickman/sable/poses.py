"""Sable's pose library. Every pose is positions for a real skeleton (see bones.py): lengths never change, elbows, knees,
wrists and neck stop where a person's do, and a standing pose must have its weight over its feet.

He is a man of few gestures: square, grounded, calm. Even fear and grief stay upright and held in.
"""
from dataclasses import replace
import numpy as np, cv2
from stickman.sable import sable
from stickman.sable.bones import Pose as P, solve

S = {}                                                              # the default stance is already shoulder wide
WIDE = dict(hips=(0, .885, 0), lf=(-.31, .04, 0), rf=(.31, .04, 0))
SIDE = dict(view=68)
CHAIR = dict(hips=(0, .50, -.05), lf=(-.28, .04, .34), rf=(.28, .04, .34), lk=(-.55, .6, 1), rk=(.55, .6, 1), ground=False, view=34)
FLOOR = dict(hips=(0, .11, 0), ground=False)
FISTS = dict(lh="fist", rh="fist")

# Bearing: feet apart, weight square, chest open, chin a little down, few and short gestures, hands low or closed.
# Never: a cocked hip, a tilted head, knees together, spread fingers by the face, both hands to the chest.
POSES = {
 "standing": {
  "idle": P(),
  "at ease": P(lw=(-.26, .87, 0), rw=(.26, .87, 0), head=(0, 8, 0), face="cold", **FISTS),
  "arms crossed": P(lw=(.17, 1.20, .17), rw=(-.17, 1.13, .19), le=(-1, -.7, .1), re=(1, -.7, .1), lh="flat", rh="fist", head=(0, 8, 0), face="cold"),
  "hands in pockets": P(lw=(-.17, .93, .09), rw=(.17, .93, .09), le=(-.45, 0, -1), re=(.45, 0, -1), lh="grip", rh="grip", lean=(-3, 0), head=(0, 4, 0), face="cold"),
  "hands behind head": P(lw=(-.10, 1.66, -.14), rw=(.10, 1.66, -.14), le=(-1, .1, .1), re=(1, .1, .1), lean=(-7, 0), face="pleased", lh="flat", rh="flat"),
  "one hand in pocket": P(lw=(-.15, .93, .09), le=(-1, 0, -.5), lh="grip", head=(12, 6, 0), face="smug"),
  "leaning on wall": P(hips=(.10, .89, 0), lean=(0, 8), lf=(-.24, .04, .05), rf=(.00, .04, .10), lw=(-.13, .93, .09), rw=(.22, .92, .06), lh="grip", rh="grip", ground=False, head=(0, 14, 0), face="cold"),
  "side view": P(view=72, lf=(-.10, .04, -.06), rf=(.10, .04, .08)),
  "three quarter": P(view=38, head=(-22, 6, 0), face="serious"),
 },
 "talking": {
  "explaining": P(lw=(-.26, 1.07, .28), rw=(.29, 1.14, .30), le=(-.7, -1, -.4), re=(.7, -1, -.4), lh="fist", rh="flat", rd=(.2, 0, 1), face="serious", mouth="e"),
  "making a point": P(rw=(.30, 1.22, .28), re=(.8, -1, -.3), rh="point", rd=(-.1, .2, 1), view=20, face="serious", mouth="a"),
  "pointing at you": P(view=34, rw=(.19, 1.33, .50), rh="point", rd=(0, 0, 1), lean=(6, 0), head=(-24, 8, 0), face="determined", mouth="e"),
  "pointing aside": P(rw=(.62, 1.36, .06), rh="point", head=(30, 4, 0), face="serious", mouth="o"),
  "pointing up": P(rw=(.34, 1.52, .16), re=(1, -.7, 0), rh="point", rd=(0, 1, 0), face="serious", mouth="a"),
  "counting": P(lw=(-.14, 1.14, .30), rw=(.14, 1.20, .30), le=(-1, -.8, -.2), re=(1, -.8, -.2), lh="flat", rh="point", ld=(.5, .2, .6), rd=(-.9, .1, .3), head=(0, 12, 0), face="pensive"),
  "small shrug": P(lw=(-.37, 1.00, .17), rw=(.37, 1.00, .17), le=(-.8, -.7, -.4), re=(.8, -.7, -.4), lh="flat", rh="flat", ld=(-1, -.1, .5), rd=(1, -.1, .5), face="bored"),
  "low voice": P(lean=(15, 0), view=26, head=(-6, 10, 0), lw=(-.22, .98, .22), lh="fist", rw=(.24, .92, .20), rh="fist", face="devious", mouth="m"),
  "enough": P(rw=(.33, 1.30, .42), rh="flat", rd=(0, 1, .05), head=(0, 9, 0), face="cold", mouth="m"),
 },
 "winning": {
  "quiet win": P(rw=(.24, 1.17, .22), re=(.9, -1, -.5), rh="fist", rd=(-.2, 1, 0), lw=(-.27, .90, 0), lh="fist", head=(0, 12, 0), face="triumph", **WIDE),
  "fist to the sky": P(rw=(.24, 1.86, 0), re=(1, 0, 0), rh="fist", rd=(0, 1, 0), lw=(-.29, .94, 0), lh="fist", head=(0, -10, 0), face="triumph", mouth="a", **WIDE),
  "roar": P(lw=(-.46, 1.22, .02), rw=(.46, 1.22, .02), le=(-.6, -1, -.2), re=(.6, -1, -.2), lh="fist", rh="fist", ld=(-.2, 1, 0), rd=(.2, 1, 0), lean=(-7, 0), head=(0, -18, 0), face="rage", mouth="a", **WIDE),
  "cold laugh": P(lean=(-8, 0), head=(0, -12, 0), lw=(-.15, .93, .09), le=(-1, 0, -.5), lh="grip", face="laughing", mouth="a"),
  "two finger salute": P(rw=(.17, 1.64, .13), re=(1, -.5, .1), rh="peace", rd=(-.55, .83, 0), head=(-10, 8, 0), view=18, face="smug"),
  "thumbs up": P(rw=(.33, 1.20, .30), re=(.9, -1, -.3), rh="thumb", rd=(1, 0, .1), face="pleased"),
  "power stance": P(lw=(-.18, 1.02, .03), rw=(.18, 1.02, .03), le=(-1, .1, -.2), re=(1, .1, -.2), lh="fist", rh="fist", ld=(.4, -.6, .3), rd=(-.4, -.6, .3), lean=(-4, 0), head=(0, -4, 0), face="proud", **WIDE),
 },
 "sad and hurt": {
  "head down": P(lean=(5, 0), slump=8, head=(0, 30, 0), lw=(-.24, .86, .06), rw=(.24, .86, .06), face="sad", **FISTS),
  "wiping one eye": P(rw=(.11, 1.49, .19), re=(1, -.8, .2), rh="fist", rd=(-.5, .85, 0), head=(0, 18, 0), lw=(-.26, .88, .02), lh="fist", face="teary"),
  "hand over eyes": P(rw=(.06, 1.60, .22), re=(1, -.7, .3), rh="flat", rd=(-.8, .6, 0), lean=(6, 0), slump=8, head=(0, 22, 0), view=24, lh="fist", face="sad"),
  "silent tears": P(head=(0, -6, 0), lw=(-.25, .86, .03), rw=(.25, .86, .03), face="crying", **FISTS),
  "on one knee": P(view=56, hips=(0, .50, 0), lf=(-.14, .08, -.46), lk=(-.1, -1, .6), rf=(.18, .04, .36), rk=(.2, .7, 1), lean=(12, 0), slump=12, head=(0, 28, 0), rw=(.17, .60, .36), rh="fist", lw=(-.24, .50, .08), lh="fist", ground=False, face="sad"),
  "hand on heart": P(rw=(-.01, 1.21, .18), re=(1, -.9, 0), rh="fist", rd=(-.9, .3, 0), head=(0, 10, 0), face="serious"),
  "holding his side": P(rw=(.04, 1.04, .16), rh="claw", lean=(14, -5), slump=8, head=(0, 8, 0), lf=(-.24, .04, 0), rf=(.22, .04, 0), hips=(0, .885, -.02), lh="fist", face="pain"),
 },
 "angry": {
  "fists clenched": P(lw=(-.34, .93, .08), rw=(.34, .93, .08), lean=(9, 0), head=(0, 16, 0), face="angry", **FISTS, **WIDE),
  "shouting": P(lw=(-.36, .99, -.12), rw=(.36, .99, -.12), lean=(20, 0), head=(0, -8, 0), hips=(0, .86, -.08), lf=(-.29, .04, 0), rf=(.29, .04, 0), face="rage", mouth="a", **FISTS),
  "raised fist": P(rw=(.34, 1.42, .24), re=(.8, -1, 0), rh="fist", rd=(0, 1, .2), lw=(-.29, .93, 0), lh="fist", lean=(9, -3), head=(0, 12, 0), face="rage", mouth="e", **WIDE),
  "accusing": P(rw=(.36, 1.30, .48), rh="point", lw=(-.29, .95, -.06), lh="fist", lean=(12, 0), head=(8, 9, 0), view=25, face="angry", mouth="a", **WIDE),
  "walking off": P(view=62, lf=(-.10, .09, -.28), rf=(.10, .04, .30), hips=(0, .87, 0), lw=(-.24, .93, .14), rw=(.24, .93, -.12), lean=(7, 0), head=(0, 14, 0), ground=False, face="cold", **FISTS),
  "fighting stance": P(view=28, hips=(0, .84, 0), lf=(-.33, .04, .14), rf=(.30, .04, -.16), lk=(-.5, 0, 1), rk=(.5, 0, 1), lw=(-.20, 1.23, .40), rw=(.22, 1.17, .22), le=(-.5, -1, .1), re=(.6, -1, 0), lean=(11, -3), head=(-14, 14, 0), face="determined", **FISTS),
  "straight punch": P(hips=(.04, .84, 0), view=55, lf=(-.16, .04, -.32), rf=(.18, .04, .36), rw=(.15, 1.37, .66), lw=(-.10, 1.33, .18), le=(-.5, -1, -.1), lean=(14, 0), twist=-28, head=(-8, 10, 0), face="rage", mouth="a", **FISTS),
  "hook": P(view=20, hips=(0, .85, 0), lf=(-.31, .04, .08), rf=(.31, .04, -.10), rw=(-.06, 1.27, .42), re=(1, .1, .1), lw=(-.24, 1.24, .18), le=(-.6, -1, 0), lean=(10, -8), twist=-30, head=(0, 12, 0), face="angry", **FISTS),
 },
 "under pressure": {
  "startled": P(lean=(-9, 0), hips=(0, .87, -.05), lw=(-.32, 1.08, .24), rw=(.32, 1.08, .24), le=(-.7, -1, -.3), re=(.7, -1, -.3), head=(0, 2, 0), face="surprised", mouth="o", lf=(-.27, .04, 0), rf=(.27, .04, 0), **FISTS),
  "braced": P(view=40, hips=(0, .76, -.08), lf=(-.30, .04, -.10), rf=(.28, .04, .20), lk=(-.5, 0, 1), rk=(.5, 0, 1), lean=(20, 0), lw=(-.08, 1.20, .42), rw=(.14, 1.28, .38), le=(-1, -.8, 0), re=(1, -.8, 0), head=(-10, 18, 0), face="determined", **FISTS),
  "forearm guard": P(rw=(-.14, 1.46, .34), re=(.6, -.5, .6), rh="fist", rd=(-1, .2, 0), lw=(-.30, 1.00, .05), lh="fist", lean=(-7, 5), head=(-18, 10, 0), face="serious", **WIDE),
  "both hands on head": P(lw=(-.16, 1.69, -.04), rw=(.16, 1.69, -.04), le=(-1, -.1, .1), re=(1, -.1, .1), lh="flat", rh="flat", lean=(6, 0), head=(0, 12, 0), face="stressed", **WIDE),
  "fist to mouth": P(rw=(.07, 1.45, .21), re=(.8, -1, .1), rh="fist", rd=(-.6, .8, 0), lw=(.04, 1.13, .17), lh="flat", le=(-1, -.8, 0), head=(0, 10, 0), face="nervous"),
  "pinching the bridge": P(rw=(.04, 1.55, .22), re=(.7, -1, .2), rh="grip", rd=(-.45, .85, 0), lw=(-.14, .93, .09), le=(-1, 0, -.5), lh="grip", head=(0, 16, 0), view=20, face="irritated"),
  "out of breath": P(view=62, hips=(0, .80, -.14), lean=(34, 0), slump=10, lw=(-.22, .62, .24), rw=(.22, .62, .24), le=(-1, 0, -.2), re=(1, 0, -.2), lh="grip", rh="grip", head=(0, -12, 0), lf=(-.27, .04, 0), rf=(.27, .04, 0), lk=(-.3, 0, 1), rk=(.3, 0, 1), face="exhausted", mouth="o"),
 },
 "thinking": {
  "chin on fist": P(rw=(.07, 1.42, .20), re=(.6, -1, .1), rh="fist", rd=(-.6, .75, 0), lw=(.11, 1.12, .18), le=(-1, -.8, 0), lh="flat", ld=(1, .1, 0), head=(0, 9, 0), face="pensive"),
  "rubbing his neck": P(rw=(.11, 1.51, -.11), re=(1, .1, .3), rh="flat", head=(10, 12, 0), lw=(-.15, .93, .09), le=(-1, 0, -.5), lh="grip", face="irritated"),
  "looking far": P(rw=(.14, 1.71, .17), rh="flat", rd=(-1, .1, 0), lean=(6, 0), view=36, head=(14, 0, 0), face="suspicious", **WIDE),
  "watching": P(view=50, head=(-28, 12, 0), lw=(-.15, .93, .09), rw=(.15, .93, .09), le=(-1, 0, -.5), re=(1, 0, -.5), lh="grip", rh="grip", face="suspicious"),
  "got it": P(rw=(.28, 1.24, .30), re=(.8, -1, -.2), rh="point", rd=(0, 1, .2), head=(0, -2, 0), face="smug"),
 },
 "moving": {
  "walk": P(view=70, lf=(-.10, .09, -.32), rf=(.10, .04, .34), hips=(0, .87, 0), lw=(-.24, .95, .22), rw=(.24, .93, -.18), lean=(4, 0), ground=False, **FISTS),
  "run": P(view=70, hips=(0, .88, 0), lf=(-.10, .36, -.48), rf=(.10, .12, .34), lk=(0, -.4, 1), lw=(-.20, 1.22, .34), rw=(.22, 1.03, -.28), le=(-.3, -.4, -1), re=(.3, .2, -1), lean=(18, 0), ground=False, face="determined", scarf=4, **FISTS),
  "sneak": P(view=68, hips=(0, .70, -.02), lean=(28, 0), lf=(-.12, .06, -.36), rf=(.12, .14, .30), lw=(-.22, .98, .34), rw=(.22, .94, .28), le=(-.5, -1, -.4), re=(.5, -1, -.4), head=(0, -14, 0), ground=False, face="suspicious", **FISTS),
  "climb": P(hips=(0, .91, 0), lw=(-.22, 1.82, .20), rw=(.24, 1.55, .20), lh="grip", rh="grip", lf=(-.20, .22, .10), rf=(.22, .52, .12), lk=(-.8, 0, 1), rk=(.8, 0, 1), ground=False, head=(0, -10, 0), face="determined", scarf=92),
  "push": P(view=70, hips=(0, .74, -.14), lean=(40, 0), lw=(-.18, 1.04, .62), rw=(.18, 1.04, .62), lh="flat", rh="flat", ld=(0, 1, .1), rd=(0, 1, .1), lf=(-.12, .04, -.58), rf=(.12, .04, .02), lk=(0, -.1, 1), head=(0, -14, 0), ground=False, face="determined", mouth="e"),
  "carry": P(view=40, lean=(-7, 0), lw=(-.21, 1.02, .34), rw=(.21, 1.02, .34), lh="grip", rh="grip", face="serious", **WIDE),
  "stumble": P(view=60, hips=(0, .80, .10), lean=(34, 0), lf=(-.12, .28, -.44), rf=(.12, .04, .22), lw=(-.40, 1.15, .42), rw=(.36, .80, .48), lh="claw", rh="fist", head=(0, -14, 0), ground=False, face="angry", mouth="o", scarf=-12),
  "swing a hammer": P(view=35, hips=(0, .85, 0), lean=(-10, -8), twist=25, lw=(-.04, 1.72, -.22), rw=(.12, 1.76, -.18), le=(-1, .2, .2), re=(1, .2, .2), lf=(-.33, .04, .12), rf=(.31, .04, -.10), face="determined", mouth="a", **FISTS),
 },
 "sitting and lying": {
  "on a chair": P(lw=(-.30, .60, .24), rw=(.30, .60, .24), lh="flat", rh="flat", ld=(0, -.3, 1), rd=(0, -.3, 1), lean=(-4, 0), head=(0, 8, 0), face="cold", **CHAIR),
  "elbows on knees": P(lean=(30, 0), lw=(.04, .72, .42), rw=(-.04, .70, .44), le=(-1, -.4, .2), re=(1, -.4, .2), lh="grip", rh="grip", head=(0, -12, 0), face="cold", **CHAIR),
  "thinking, seated": P(lean=(27, 0), rw=(.08, 1.00, .42), re=(.5, -1, .3), rh="fist", rd=(-.5, .85, 0), lw=(-.06, .68, .42), le=(-1, -.3, .2), lh="flat", head=(0, 4, 0), face="pensive", **CHAIR),
  "cross-legged": P(lf=(.14, .06, .20), rf=(-.14, .08, .26), lk=(-1, .1, .4), rk=(1, .1, .4), lw=(-.40, .24, .22), rw=(.40, .24, .22), face="calm", **FISTS, **FLOOR),
  "resting on a knee": P(view=42, lf=(-.18, .06, .62), lk=(-.6, .1, 1), rf=(.18, .05, .34), rk=(.3, 1, .2), lean=(-8, 0), rw=(.22, .54, .42), re=(.6, -1, 0), rh="fist", lw=(-.26, .06, -.24), lh="flat", ld=(0, 0, -1), head=(-8, 8, 0), face="cold", **FLOOR),
  "lying down": P(hips=(.05, .13, 0), lean=(0, -90), lf=(.93, .09, .09), rf=(.88, .18, -.09), lk=(0, 1, .2), rk=(0, 1, -.2), lw=(-.20, .22, .10), rw=(.04, .20, .12), le=(0, -1, .5), re=(0, 1, .3), head=(0, 0, 0), ground=False, face="asleep", scarf=0),
 },
}
PROPS = {"on a chair": "stool", "elbows on knees": "stool", "thinking, seated": "stool", "leaning on wall": "wall", "push": "wall"}
ALL = {n: p for g in POSES.values() for n, p in g.items()}


def check():
    return {n: bad for n, p in ALL.items() if (bad := solve(p)[1])}


def tile(P_, k=.40, prop=""):
    im = sable.raster(sable.svg(P_), int(sable.W)); a = im[..., 3]
    xs = np.where(a.max(0) > .1)[0]; cx = int((xs[0] + xs[-1]) / 2)
    pad = np.zeros((sable.H, sable.W + 600, 4), np.float32); pad[:, 300:300 + sable.W] = im
    top, bottom = sable.BASE - 650, sable.BASE + 40
    c = pad[top:bottom, 300 + cx - 290: 300 + cx + 290]
    bg = np.full(c.shape[:2] + (3,), (.93, .925, .91), np.float32)
    floor = sable.BASE - top + 8
    cv2.line(bg, (60, floor), (520, floor), (.72, .71, .70), 3, cv2.LINE_AA)
    mid = 290 - (cx - sable.W // 2)                                   # where x = 0 lies in the tile
    if prop == "stool":
        y = floor - int(.43 * sable.UNITS); cv2.rectangle(bg, (mid - 55, y), (mid + 25, y + 14), (.55, .56, .60), -1)
        for x in (mid - 46, mid + 16): cv2.line(bg, (x, y), (x, floor), (.55, .56, .60), 7, cv2.LINE_AA)
    if prop == "wall":
        x = np.where(c[..., 3].max(0) > .5)[0][-1] - 8
        cv2.rectangle(bg, (int(x), floor - 540), (int(x) + 34, floor), (.66, .67, .70), -1)
    a = c[..., 3:]; out = ((c[..., :3] * a + bg * (1 - a)) * 255).astype(np.uint8)[..., ::-1]
    return cv2.resize(out, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)


def sheet(groups):
    from stickman.sable.sheet import grid, OUT
    groups = [g for g in POSES if g in groups] if groups else list(POSES)
    pages = [("standing_talking", ["standing", "talking"]), ("winning_sad", ["winning", "sad and hurt"]), ("angry_pressure", ["angry", "under pressure"]),
             ("thinking_moving", ["thinking", "moving"]), ("sitting_lying", ["sitting and lying"])]
    for file, gs in pages:
        if not set(gs) & set(groups): continue
        items = [(n, tile(p, prop=PROPS.get(n, ""))) for g in gs for n, p in POSES[g].items()]
        cv2.imwrite(str(OUT / f"poses_{file}.png"), grid(items, 6, "Sable - " + " and ".join(gs)))
    print(len(ALL), "poses; problems:", check() or "none")
