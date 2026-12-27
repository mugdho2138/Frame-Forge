"""Common props in Sable's line style, at real size (303 units = 1 m, the same as the people).

PROPS[group][name]() -> (svg, (x0, y0, x1, y1)). The origin is where the thing stands (or is held); y goes up as negative.
place(name, x, y, k) puts one into a scene.    python3 -m stickman.sable.props OUTDIR
"""
import sys
import numpy as np, cv2
from stickman.sable import sable
from stickman.sable.sable import INK

WOOD, WOOD2, IRON, STEEL, BRASS = "#a87c52", "#8c6240", "#5b5a62", "#a9adb3", "#cfa349"
GREEN, RED, BLUE, CARD, BONE, GLOW, FLAME = "#6f7d5a", "#b5503f", "#5d7590", "#c9a274", "#e9e4da", "#ffd97a", "#f08a35"


def R(x, y, w, h, c, r=4, lw=7): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{INK}" stroke-width="{lw}" stroke-linejoin="round"/>'
def P(d, c, lw=7): return f'<path d="{d}" fill="{c}" stroke="{INK}" stroke-width="{lw}" stroke-linejoin="round" stroke-linecap="round"/>'
def L(d, w=5, c=INK): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def C(x, y, r, c, lw=7): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{INK}" stroke-width="{lw}"/>'
def T(d, w, c): return L(d, w + 11) + L(d, w, c)                                     # a rod, pipe or rope with its outline
def glow(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GLOW}" opacity=".22"/><circle cx="{x}" cy="{y}" r="{r*.6}" fill="{GLOW}" opacity=".25"/>'
def flame(x, y, k=1.0):
    return (glow(x, y - 30 * k, 70 * k) + P(f"M{x} {y}C{x-34*k} {y-8*k} {x-26*k} {y-46*k} {x-4*k} {y-78*k}C{x} {y-52*k} {x+14*k} {y-56*k} {x+16*k} {y-66*k}C{x+36*k} {y-36*k} {x+30*k} {y-4*k} {x} {y}Z", FLAME, 5)
            + f'<path d="M{x} {y-6*k}C{x-16*k} {y-10*k} {x-12*k} {y-28*k} {x} {y-42*k}C{x+14*k} {y-26*k} {x+16*k} {y-10*k} {x} {y-6*k}Z" fill="{GLOW}"/>')


# ── lanterns and torches ──
def oil_lantern():
    s = glow(0, -62, 90) + L("M-30 -108C-44 -168 44 -168 30 -108", 6) + R(-38, -22, 76, 22, IRON) + P("M-26 -22C-40 -48 -40 -82 -22 -96L22 -96C40 -82 40 -48 26 -22Z", "#f6e3a8") + flame(0, -34, .55)
    return s + R(-28, -112, 56, 18, IRON) + L("M-36 -22L-30 -108M36 -22L30 -108", 5) + R(-12, -126, 24, 14, IRON), (-80, -170, 80, 6)
def cage_lantern():
    s = L("M0 -200V-152", 6) + C(0, -146, 9, IRON) + glow(0, -76, 100) + P("M-44 -118L0 -140L44 -118Z", IRON) + R(-36, -118, 72, 92, "#f6e3a8", 3) + flame(0, -40, .6)
    return s + L("M-12 -118V-26M14 -118V-26M-36 -72H36", 5) + P("M-44 -26H44L28 -6H-28Z", IRON), (-80, -205, 80, 6)
def paper_lantern():
    s = L("M0 -200V-160", 6) + glow(0, -92, 100) + P("M-24 -156C-74 -140 -74 -46 -24 -30L24 -30C74 -46 74 -140 24 -156Z", RED)
    return s + L("M-24 -154C-42 -120 -42 -66 -24 -32M24 -154C42 -120 42 -66 24 -32M0 -156V-30", 4) + R(-28, -170, 56, 16, IRON) + R(-28, -32, 56, 16, IRON) + L("M0 -16V10", 6, BRASS), (-90, -200, 90, 20)
def camp_lantern():
    s = L("M-34 -132C-34 -172 34 -172 34 -132", 6) + glow(0, -80, 95) + R(-42, -34, 84, 34, GREEN) + R(-34, -112, 68, 78, "#f3f6e8") + L("M-12 -110V-36M12 -110V-36", 5)
    return s + R(-42, -138, 84, 28, GREEN) + C(0, -16, 7, BONE, 4), (-90, -175, 90, 6)
def candle_lantern():
    s = C(0, -138, 14, "none") + P("M-40 -100L0 -126L40 -100Z", BRASS) + glow(0, -60, 80) + R(-32, -100, 64, 88, "#f6e3a8", 2) + R(-9, -48, 18, 34, BONE, 2, 4) + flame(0, -50, .38)
    return s + R(-40, -14, 80, 14, BRASS), (-70, -156, 70, 6)
def fire_torch(): return flame(4, -150, 1.0) + T("M0 0L2 -118", 15, WOOD) + R(-17, -154, 40, 40, "#6e5a48", 8) + L("M-15 -140L20 -128M-15 -126L18 -116", 4), (-60, -240, 68, 8)
def flashlight():
    s = f'<path d="M58 -52L190 -96V20L58 -16Z" fill="{GLOW}" opacity=".35"/>'
    return s + R(-76, -46, 100, 24, IRON, 6) + P("M24 -46L58 -56V-12L24 -22Z", IRON) + R(54, -56, 9, 44, "#f6e3a8", 3, 5) + R(-44, -52, 22, 8, RED, 3, 4), (-90, -100, 195, 24)
def candle(): return R(-34, -12, 68, 12, BRASS, 6) + R(-14, -78, 28, 68, BONE, 4) + L("M-14 -62q8 14 12 2", 4) + flame(0, -84, .45), (-50, -135, 50, 6)


# ── boxes ──
def cardboard_box():
    return R(-80, -110, 160, 110, CARD) + R(-84, -134, 168, 26, "#b98f62") + R(-14, -134, 28, 56, "#dcc39a", 1, 4) + L("M-58 -40v-24M-68 -54l10 -12l10 12M-34 -40v-24M-44 -54l10 -12l10 12", 4), (-95, -145, 95, 6)
def wooden_crate():
    return R(-80, -150, 160, 150, WOOD) + R(-80, -150, 160, 24, WOOD2) + R(-80, -24, 160, 24, WOOD2) + T("M-58 -122L58 -28", 18, WOOD2) + "".join(C(x, y, 3.5, INK, 2) for x in (-64, 64) for y in (-138, -12)), (-92, -160, 92, 6)
def ammo_box():
    return R(-78, -82, 156, 82, GREEN) + R(-84, -104, 168, 24, GREEN) + L("M-30 -104C-30 -132 30 -132 30 -104", 7) + R(-12, -92, 24, 30, IRON, 3, 5) + L("M-56 -44H-16M-56 -28H-26", 5, "#d9d3a8"), (-95, -135, 95, 6)
def metal_chest():
    return R(-95, -86, 190, 86, STEEL) + P("M-95 -86C-95 -138 95 -138 95 -86Z", STEEL) + R(-70, -114, 14, 114, IRON, 2, 5) + R(56, -114, 14, 114, IRON, 2, 5) + R(-16, -98, 32, 34, BRASS, 4, 5) + L("M0 -86v10", 5), (-108, -135, 108, 6)
def treasure_chest():
    s = R(-90, -82, 180, 82, WOOD) + P("M-90 -82C-90 -150 90 -150 90 -82Z", WOOD) + R(-90, -90, 180, 14, BRASS, 2, 5) + R(-64, -122, 14, 122, BRASS, 2, 5) + R(50, -122, 14, 122, BRASS, 2, 5)
    return s + R(-18, -96, 36, 40, BRASS, 6, 5) + C(0, -80, 5, INK, 2) + L("M0 -78v12", 5), (-102, -140, 102, 6)
def toolbox():
    return L("M-36 -84C-36 -126 36 -126 36 -84", 9) + R(-90, -88, 180, 88, RED) + R(-90, -60, 180, 8, IRON, 1, 4) + R(-50, -70, 16, 28, STEEL, 2, 4) + R(34, -70, 16, 28, STEEL, 2, 4), (-102, -128, 102, 6)
def barrel():
    return P("M-60 -210C-90 -150 -90 -60 -60 0L60 0C90 -60 90 -150 60 -210Z", WOOD) + L("M-34 -208C-48 -140 -48 -70 -34 -2M34 -208C48 -140 48 -70 34 -2M0 -208V-2", 4) + R(-76, -176, 152, 18, IRON, 6, 5) + R(-76, -52, 152, 18, IRON, 6, 5), (-95, -220, 95, 6)
def oil_drum():
    return R(-72, -224, 144, 224, BLUE, 10) + R(-78, -232, 156, 18, STEEL, 6, 5) + R(-78, -160, 156, 14, BLUE, 6, 5) + R(-78, -78, 156, 14, BLUE, 6, 5) + P("M0 -138L28 -92H-28Z", "#e2bd45", 5) + L("M0 -124v16M0 -100v0", 5), (-92, -242, 92, 6)


# ── locks ──
def padlock(): return T("M-30 -74V-106C-30 -150 30 -150 30 -106V-74", 13, STEEL) + R(-48, -86, 96, 86, BRASS, 12) + C(0, -52, 11, INK, 2) + L("M0 -48v24", 9), (-64, -155, 64, 6)
def round_lock(): return T("M-28 -88V-108C-28 -148 28 -148 28 -108V-88", 13, STEEL) + C(0, -54, 54, STEEL) + C(0, -54, 34, IRON, 5) + C(0, -60, 8, INK, 2) + L("M0 -58v18", 7), (-66, -155, 66, 6)
def combination_lock():
    s = T("M-28 -92V-112C-28 -152 28 -152 28 -112V-92", 13, STEEL) + R(-56, -100, 112, 100, IRON, 14) + R(-42, -72, 84, 40, BONE, 4, 5)
    return s + L("M-14 -72V-32M14 -72V-32", 4) + L("M-28 -62v20M-4 -62h9l-6 20M22 -62h12v9h-10v11h10", 4.5), (-70, -158, 70, 6)
def chain_lock():
    link = lambda x, i: f'<g transform="translate({x} -96)">' + (T("M-18 -13H18C34 -13 34 13 18 13H-18C-34 13 -34 -13 -18 -13Z", 9, STEEL) if i % 2 == 0 else T("M-20 0H20", 11, STEEL)) + "</g>"
    return "".join(link(x, i) for i, x in enumerate(range(-126, 130, 42))) + f'<g transform="translate(0 0) scale(.78)">{padlock()[0]}</g>', (-170, -135, 170, 8)
def keypad_lock():
    s = R(-62, -176, 124, 176, IRON, 12) + R(-44, -160, 88, 34, "#9fd8a0", 4, 5) + L("M-30 -143h0M-10 -143h0M10 -143h0M30 -143h0", 9)
    return s + "".join(R(x, y, 24, 22, BONE, 4, 4) for y in (-112, -82, -52, -24) for x in (-44, -12, 20)), (-74, -186, 74, 6)
def door_latch(): return R(-90, -92, 118, 72, STEEL, 6) + T("M-70 -56H76", 18, IRON) + R(52, -84, 38, 56, STEEL, 4) + T("M-42 -56V-108", 14, IRON) + C(-42, -112, 13, IRON, 5) + "".join(C(x, y, 4, INK, 2) for x in (-78, 14) for y in (-80, -32)), (-104, -134, 104, -6)


# ── keys ──
def old_key(): return T("M-20 -40H92", 14, BRASS) + T("M62 -38V-6M88 -38V-12", 12, BRASS) + C(-52, -40, 34, BRASS) + C(-52, -40, 14, "#e8ecea", 6), (-96, -82, 108, 6)
def house_key(): return P("M-8 -52H86L100 -40L86 -28H74L66 -38L56 -28H46L38 -38L28 -28H-8Z", STEEL) + C(-40, -40, 36, STEEL) + C(-48, -40, 10, "#e8ecea", 5), (-86, -86, 112, -2)
def key_ring():
    k = lambda a: f'<g transform="rotate({a} 0 -112) translate(0 -96)">' + T("M0 0V66", 11, BRASS) + T("M2 46H22M2 64H18", 9, BRASS) + C(0, 0, 17, BRASS, 6) + "</g>"
    return C(0, -128, 34, "none", 18) + C(0, -128, 34, "none", 6).replace(INK, STEEL) + k(48) + k(-46) + k(0), (-110, -176, 110, 20)
def key_card(): return R(-70, -96, 140, 92, "#dfe3e8", 12) + R(-70, -80, 140, 20, INK, 0, 2) + R(-52, -44, 34, 26, BRASS, 5, 4) + L("M8 -38H48M8 -24H34", 5), (-84, -108, 84, 6)


# ── bars and doors (a jail opening is about 1.1 m wide, 2.2 m high) ──
def straight_bars(): return R(-170, -670, 340, 26, IRON, 4) + R(-170, -26, 340, 26, IRON, 4) + "".join(T(f"M{x} -644V-26", 15, STEEL) for x in range(-135, 140, 54)), (-180, -680, 180, 8)
def cross_bars(): return "".join(T(f"M{x} -430V-20", 14, STEEL) for x in range(-135, 140, 68)) + "".join(T(f"M-150 {y}H150", 14, STEEL) for y in range(-365, -40, 76)) + "".join(R(-166, y, 332, 22, IRON) for y in (-446, -22)), (-178, -454, 178, 8)
def bent_bars():
    s = R(-170, -670, 340, 26, IRON) + R(-170, -26, 340, 26, IRON)
    for x in range(-135, 140, 54):
        b = {-27: -72, 27: 72}.get(x, 0)
        s += T(f"M{x} -644C{x} -470 {x+b} -460 {x+b} -340C{x+b} -220 {x} -210 {x} -26", 15, STEEL)
    return s, (-180, -680, 180, 8)
def sawn_bars():
    s = R(-170, -670, 340, 26, IRON) + R(-170, -26, 340, 26, IRON)
    for x in range(-135, 140, 54):
        s += (T(f"M{x} -644V-428l{6 if x < 0 else -6} 12", 15, STEEL) + T(f"M{x} -26V-160l{-5 if x < 0 else 5} -14", 15, STEEL)) if abs(x) < 60 else T(f"M{x} -644V-26", 15, STEEL)
    return s, (-180, -680, 180, 8)
def jail_door():
    s = R(-180, -700, 360, 700, "none", 4, 30) + R(-180, -700, 360, 700, "none", 4, 14).replace(INK, IRON) + "".join(T(f"M{x} -686V-14", 14, STEEL) for x in range(-125, 130, 50))
    return s + R(-172, -470, 344, 22, IRON) + R(-172, -240, 344, 22, IRON) + R(92, -400, 78, 96, IRON, 8) + C(131, -362, 11, INK, 2) + L("M131 -356v26", 9), (-200, -718, 200, 8)
def steel_door():
    s = R(-180, -700, 360, 700, STEEL, 6) + R(-150, -670, 300, 640, "#9aa0a8", 4, 5) + R(-72, -590, 144, 110, "#31404c", 8) + "".join(L(f"M{x} -586V-484", 9, STEEL) for x in (-24, 24))
    return s + R(-70, -200, 140, 34, IRON, 4) + R(80, -380, 56, 22, IRON, 8, 5) + "".join(C(x, y, 6, IRON, 4) for x in (-164, 164) for y in (-650, -450, -250, -50)), (-190, -710, 190, 8)
def wooden_door():
    s = R(-180, -690, 360, 690, WOOD, 6) + L("M-108 -686V-4M-36 -686V-4M36 -686V-4M108 -686V-4", 5) + R(-180, -580, 250, 34, IRON, 4) + R(-180, -150, 250, 34, IRON, 4)
    return s + C(128, -350, 24, "none", 16) + C(128, -350, 24, "none", 7).replace(INK, BRASS) + C(128, -376, 9, IRON, 4), (-192, -700, 192, 8)
def vault_door():
    s = C(0, -360, 340, IRON) + C(0, -360, 290, STEEL) + "".join(C(int(315 * np.cos(a)), int(-360 + 315 * np.sin(a)), 13, BONE, 5) for a in np.linspace(0, 6.283, 13)[:-1])
    s += "".join(T(f"M0 -360L{int(150*np.cos(a))} {int(-360+150*np.sin(a))}", 22, IRON) + C(int(150 * np.cos(a)), int(-360 + 150 * np.sin(a)), 24, IRON) for a in np.linspace(-1.571, 4.712, 6)[:-1])
    return s + C(0, -360, 56, BRASS), (-356, -716, 356, -4)


# ── ways up and down ──
def wood_ladder(): return T("M-70 0L-52 -600M70 0L52 -600", 20, WOOD) + "".join(T(f"M{-68 + i * 2} {-60 - i * 74}H{68 - i * 2}", 13, WOOD2) for i in range(8)), (-95, -615, 95, 10)
def metal_ladder(): return T("M-62 0V-560C-62 -620 -20 -620 -20 -578M62 0V-560C62 -620 104 -620 104 -578", 14, STEEL) + "".join(T(f"M-62 {y}H62", 10, STEEL) for y in range(-60, -560, -74)), (-90, -635, 130, 10)
def rope_ladder(): return T("M-58 -600C-70 -400 -46 -200 -58 0M58 -600C46 -400 70 -200 58 0", 9, CARD) + "".join(T(f"M-60 {y}H60", 14, WOOD) for y in range(-50, -580, -76)) + T("M-84 -604H84", 16, WOOD2), (-100, -618, 100, 10)
def rope_coil(): return "".join(f'<ellipse cx="0" cy="{-22 - i * 17}" rx="{92 - i * 4}" ry="24" fill="none" stroke="{INK}" stroke-width="26"/><ellipse cx="0" cy="{-22 - i * 17}" rx="{92 - i * 4}" ry="24" fill="none" stroke="{CARD}" stroke-width="14"/>' for i in range(5)) + T("M70 -40C130 -30 120 -6 150 -8", 14, CARD), (-115, -125, 165, 12)
def hanging_rope(): return T("M0 -600C14 -420 -14 -220 4 -40", 15, CARD) + "".join(C(x, y, 17, CARD) for x, y in ((3, -440), (-4, -250), (3, -70))) + T("M4 -56l-14 44M4 -56l2 50M4 -56l18 42", 5, CARD), (-60, -612, 60, 6)
def sheet_rope():
    s = ""
    for i, c in enumerate([BONE, "#cdd8e4", BONE, "#cdd8e4"]):
        y = -600 + i * 145
        s += P(f"M-20 {y}C-34 {y+50} -4 {y+100} -16 {y+140}L18 {y+140}C6 {y+100} 36 {y+50} 20 {y}Z", c) + L(f"M-4 {y+16}C-14 {y+60} 8 {y+90} 0 {y+122}", 4) + P(f"M-30 {y+138}C-30 {y+112} 32 {y+116} 30 {y+140}C32 {y+166} -32 {y+164} -30 {y+138}Z", c)
    return s, (-70, -612, 70, 30)
def chain(): return "".join(f'<g transform="translate(0 {y})">' + (T("M0 -30C18 -30 18 30 0 30C-18 30 -18 -30 0 -30Z", 9, STEEL) if i % 2 == 0 else T("M0 -28V28", 11, STEEL)) + "</g>" for i, y in enumerate(range(-460, -10, 46))), (-60, -500, 60, 30)


# ── things to fight and break out with ──
def bat(): return P("M-8 0C-10 -90 -26 -170 -26 -224C-26 -262 26 -262 26 -224C26 -170 10 -90 8 0Z", WOOD) + R(-16, -8, 32, 14, WOOD2, 6) + L("M-9 -30l18 -8M-9 -52l18 -8", 5), (-50, -265, 50, 14)
def pipe(): return T("M0 0V-230C0 -256 26 -256 34 -244", 18, STEEL) + R(-17, -16, 34, 18, IRON, 3, 5), (-40, -270, 60, 10)
def crowbar(): return T("M-4 4L12 -20L2 -228C0 -270 50 -270 54 -234", 14, RED), (-30, -280, 75, 16)
def shovel(): return T("M0 -74V-278", 13, WOOD) + T("M-22 -280H22", 12, WOOD2) + P("M-42 -82H42C42 -30 16 -6 0 4C-16 -6 -42 -30 -42 -82Z", STEEL) + L("M0 -80V-44", 6), (-60, -296, 60, 12)
def axe(): return T("M0 0L6 -240", 15, WOOD) + P("M8 -250C40 -250 56 -266 84 -262C96 -230 96 -200 84 -170C58 -170 40 -196 6 -198Z", STEEL) + P("M8 -250L-22 -244V-204L6 -198Z", IRON), (-40, -278, 105, 12)
def hammer(): return T("M0 0V-150", 14, WOOD) + P("M-46 -188H30C54 -186 62 -168 62 -152L40 -156C36 -162 30 -162 22 -156H-46Z", IRON), (-65, -200, 80, 12)
def kitchen_knife(): return R(-13, -64, 26, 66, WOOD2, 8) + P("M-13 -64V-190C10 -168 20 -128 15 -64Z", STEEL) + C(0, -44, 3, INK, 2) + C(0, -18, 3, INK, 2), (-40, -200, 40, 10)


# ── furniture ──
def stool(): return T("M-44 -128L-60 0M44 -128L60 0M0 -128V0", 13, WOOD2) + T("M-52 -50H52", 9, WOOD2) + R(-66, -146, 132, 24, WOOD, 8), (-80, -156, 80, 10)
def bench(): return T("M-150 -128V0M150 -128V0", 20, IRON) + R(-190, -150, 380, 28, WOOD, 6), (-200, -160, 200, 10)
def table(): return T("M-130 -218V0M130 -218V0", 18, WOOD2) + R(-170, -238, 340, 26, WOOD, 6), (-182, -248, 182, 10)
def chair(): return T("M-56 -138V0M56 -138V0M-56 -138V-286", 14, WOOD2) + R(-66, -152, 132, 20, WOOD, 6) + R(-70, -288, 26, 72, WOOD, 8), (-82, -298, 82, 10)
def bunk_bed():
    s = T("M-285 0V-520M285 0V-520", 20, IRON)
    for y in (-150, -420):
        s += R(-285, y, 570, 26, IRON) + R(-270, y - 44, 540, 46, BONE, 16) + R(-258, y - 66, 120, 30, "#cdd8e4", 14) + P(f"M-70 {y-48}H272V{y}H-70Z", "#8a8f9c")
    return s + T("M180 -20V-420M250 -20V-420M180 -110H250M180 -220H250M180 -320H250", 8, STEEL), (-300, -532, 300, 10)
def bucket(): return L("M-50 -98C-50 -156 50 -156 50 -98", 6) + P("M-56 -100H56L42 0H-42Z", STEEL) + R(-62, -110, 124, 16, STEEL, 6, 5) + L("M-48 -40H48", 4), (-75, -148, 75, 6)


_g = lambda *f: {x.__name__.replace("_", " "): x for x in f}
PROPS = {
    "lanterns and torches": _g(oil_lantern, cage_lantern, paper_lantern, camp_lantern, candle_lantern, fire_torch, flashlight, candle),
    "boxes": _g(cardboard_box, wooden_crate, ammo_box, metal_chest, treasure_chest, toolbox, barrel, oil_drum),
    "locks and keys": _g(padlock, round_lock, combination_lock, chain_lock, keypad_lock, door_latch, old_key, house_key, key_ring, key_card),
    "bars and doors": _g(straight_bars, cross_bars, bent_bars, sawn_bars, jail_door, steel_door, wooden_door, vault_door),
    "ladders and ropes": _g(wood_ladder, metal_ladder, rope_ladder, rope_coil, hanging_rope, sheet_rope, chain),
    "tools and weapons": _g(bat, pipe, crowbar, shovel, axe, hammer, kitchen_knife),
    "furniture": _g(stool, bench, table, chair, bunk_bed, bucket),
}
ALL = {n: f for g in PROPS.values() for n, f in g.items()}


# small things are drawn big so their detail is clean; these bring them down to their real size in a scene
REAL = {"oil lantern": .6, "cage lantern": .65, "paper lantern": .7, "camp lantern": .55, "candle lantern": .55, "fire torch": .8, "flashlight": .65,
        "candle": .55, "padlock": .22, "round lock": .22, "combination lock": .22, "chain lock": .5, "keypad lock": .36, "door latch": .38,
        "old key": .24, "house key": .15, "key ring": .28, "key card": .2, "hammer": .53, "kitchen knife": .47, "barrel": 1.25, "oil drum": 1.15}


def place(name, x=0, y=0, k=1.0):
    """The prop as an SVG group at x, y of a picture drawn in the people's units. k=1 is its real size."""
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k * REAL.get(name, 1.0)})">{ALL[name]()[0]}</g>'


def tile(name, W=300, H=300):
    s, (x0, y0, x1, y1) = ALL[name]()
    k = min((W - 30) / (x1 - x0), (H - 62) / (y1 - y0), 1.25); vw, vh = W / k, H / k
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="{(x0+x1)/2 - vw/2} {(y0+y1)/2 - (H-30)/2/k} {vw} {vh}">{s}</svg>'
    im = sable.raster(svg); a = im[..., 3:4]
    bg = (np.array((232, 236, 237)) * (1 - a) + im[..., 2::-1] * 255 * a + .5).astype(np.uint8).copy()
    cv2.putText(bg, name, (10, H - 10), cv2.FONT_HERSHEY_DUPLEX, .52, (40, 38, 42), 1, cv2.LINE_AA)
    return bg


def size_check(out):
    """People and props together at real size, so a wrong size shows at once."""
    from stickman.sable.people import Person, TOPS, SKIN
    from stickman.sable.bones import Pose
    W, H = 2600, 900
    def body(svg, x): return f'<g transform="translate({x} 0)">{svg[svg.index(">") + 1:-6]}</g>'
    s = body(sable.svg(Pose(view=34)), 150) + place("jail door", 480) + body(Person("man", SKIN[1], TOPS[0]).svg(), 780)
    s += place("barrel", 990) + place("wooden crate", 1180) + place("table", 1470) + place("oil lantern", 1420, -238) + place("padlock", 1540, -238)
    s += place("old key", 1600, -240) + place("chair", 1750) + place("bunk bed", 2180) + place("bucket", 2560)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 -{H - 60} {W + 80} {H}">{s}<path d="M0 6H2680" stroke="#96969c" stroke-width="5"/></svg>'
    im = sable.raster(svg); a = im[..., 3:4]
    cv2.imwrite(out, (np.array((232, 236, 237)) * (1 - a) + im[..., 2::-1] * 255 * a + .5).astype(np.uint8))


if __name__ == "__main__":
    from stickman.sable.people import grid
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/props"
    import os; os.makedirs(out, exist_ok=True)
    for i, (group, items) in enumerate(PROPS.items(), 1):
        n = len(items); cols = 4 if n > 6 else 3
        cv2.imwrite(f"{out}/Sable props {i} {group}.png", grid([tile(x) for x in items], cols))
    size_check(f"{out}/Sable props 0 real size.png")
    print(len(ALL), "props")
