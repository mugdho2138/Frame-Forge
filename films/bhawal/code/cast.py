"""The people of the Bhawal film, 1909 to 1946."""
from math import sin, cos, pi
from stickman import stick
from stickman.stick import INK, _rgb, _shade, rope


def _fill(p, c, w=0.018):
    p.k.set_source_rgb(*_rgb(c)); p.k.fill_preserve(); p.ink(w)


@stick.extra("shawl", on="body")
def shawl(p, L, P):
    """Fine wool over both shoulders with a woven border."""
    k = p.k
    for s, y, w in ((-1, 0.00, 0.105), (1, -0.17, 0.135)):
        q = [(s * 0.075, 0.585), (s * 0.225, 0.500), (s * 0.262, 0.27), (s * 0.250, y), (s * (0.250 - w), y - 0.015), (s * 0.085, 0.30)]
        p.curve(q, True); p.soft(L.scarf_cloth if hasattr(L, "scarf_cloth") else L.trim, -0.2, 0, 0.2, 0.6); k.fill()
        k.save(); p.curve(q, True); k.clip()
        for d, c, t in ((0.030, L.streak or "e2b23c", 0.026), (0.062, L.streak or "e2b23c", 0.008)):
            k.move_to(s * 0.30, y + d); k.line_to(0, y + d - 0.012); p.ink(t, c)
            k.move_to(s * (0.066 + d * 0.8), 0.62); k.curve_to(s * (0.075 + d), 0.40, s * (0.082 + d), 0.2, s * (0.25 - w + d * 0.7), y - 0.03); p.ink(t * 0.8, c)
        for i in range(4):  # small woven flowers
            p.oval(s * (0.190 + 0.012 * (-1) ** i), y + 0.13 + i * 0.09, 0.011, 0.017); k.set_source_rgba(*_rgb(L.streak or "e2b23c"), 0.9); k.fill()
        k.restore(); p.curve(q, True); p.ink(0.026)


@stick.extra("ash")
def ash(p, L, P):
    k, x = p.k, P.turn * 0.118
    for d, w in ((0.128, 0.105), (0.106, 0.112)):
        k.move_to(x - w, d - 0.004); k.curve_to(x - w * 0.4, d + 0.010, x + w * 0.4, d + 0.010, x + w, d - 0.004); p.ink(0.012, "f2efe9", 0.85)
    for a, b in ((-0.175, -0.045), (0.180, -0.050)):
        for i in range(3):
            k.move_to(x * 0.8 + a - 0.03, b - i * 0.016); k.line_to(x * 0.8 + a + 0.03, b + 0.010 - i * 0.016); p.ink(0.010, "f2efe9", 0.55)


@stick.extra("ash_body", on="body")
def ash_body(p, L, P):
    k = p.k
    for a, b, n in ((-0.10, 0.40, 4), (0.09, 0.34, 4), (-0.07, 0.17, 3), (0.10, 0.12, 3)):
        for i in range(n):
            k.move_to(a - 0.045, b - i * 0.019); k.curve_to(a - 0.01, b + 0.012 - i * 0.019, a + 0.02, b - i * 0.019, a + 0.050, b + 0.016 - i * 0.019); p.ink(0.011, "f4f1eb", 0.55)


@stick.extra("lotus", on="body")
def lotus(p, L, P):
    """Crossed legs, when he sits."""
    if P.y > -0.4:
        return
    f = [(-0.205, 0.10), (-0.215, 0.02), (-0.10, -0.06), (0.10, -0.06), (0.215, 0.02), (0.205, 0.10)]
    p.curve(f, True); p.soft(L.low_color, -0.2, -0.05, 0.2, 0.08); p.k.fill_preserve(); p.ink(0.024)
    for s in (1, -1):
        q = [(s * 0.17, 0.02), (s * 0.33, 0.00), (s * 0.40, -0.045), (s * 0.28, -0.088), (s * 0.05, -0.085), (-s * 0.15, -0.075)]
        p.curve(q); p.ink(0.050)
        p.k.move_to(-s * 0.13, -0.072); p.k.line_to(-s * 0.225, -0.060); p.ink(0.052)


@stick.extra("scar", on="body")
def scar(p, L, P):
    """The irregular scar on the outer side of his left ankle."""
    if P.y < -0.4:
        return
    k = p.k
    x, y = P.fr[0] - P.x + 0.004, -(stick.HIP + P.y) + P.fr[1] + 0.095
    p.oval(x, y, 0.029, 0.062); k.set_source_rgb(*_rgb(L.skin)); k.fill_preserve(); p.ink(0.012)
    k.move_to(x - 0.006, y + 0.034); k.line_to(x + 0.010, y + 0.012); k.line_to(x - 0.008, y - 0.006); k.line_to(x + 0.008, y - 0.034); p.ink(0.015, "b07a6c")
    for d in (0.022, 0.002, -0.020):
        k.move_to(x - 0.013, y + d); k.line_to(x + 0.013, y + d + 0.005); p.ink(0.006, "8a5a4e")


@stick.extra("ghomta@back")
def ghomta_back(p, L, P):
    k = p.k
    p.curve([(0, 0.400), (0.27, 0.32), (0.390, 0.06), (0.385, -0.20), (0.350, -0.46), (0, -0.50), (-0.350, -0.46), (-0.385, -0.20), (-0.390, 0.06), (-0.27, 0.32)], True)
    p.soft(L.hat_color, -0.2, -0.4, 0.2, 0.3, 0.68, 0.92); k.fill_preserve(); p.ink(0.034)


@stick.extra("ghomta")
def ghomta(p, L, P):
    """The end of the saree over the head."""
    k, t = p.k, P.turn * 0.05

    def cloth():
        k.move_to(-0.335, -0.33); k.curve_to(-0.415, -0.12, -0.415, 0.14, -0.290, 0.300); k.curve_to(-0.16, 0.425, 0.16, 0.425, 0.290, 0.300); k.curve_to(0.415, 0.14, 0.415, -0.12, 0.335, -0.33)
        k.curve_to(0.285, -0.22, 0.300, 0.02, 0.262 + t, 0.120); k.curve_to(0.18 + t, 0.255, -0.18 + t, 0.255, -0.262 + t, 0.120); k.curve_to(-0.300, 0.02, -0.285, -0.22, -0.335, -0.33); k.close_path()
    cloth(); p.soft(L.hat_color, -0.3, -0.2, 0.2, 0.35, 0.86, 1.04); k.fill()
    k.save(); cloth(); k.clip()
    k.move_to(-0.335, -0.33); k.curve_to(-0.285, -0.22, -0.300, 0.02, -0.262 + t, 0.120); k.curve_to(-0.18 + t, 0.255, 0.18 + t, 0.255, 0.262 + t, 0.120); k.curve_to(0.300, 0.02, 0.285, -0.22, 0.335, -0.33); p.ink(0.060, L.trim)
    for a in (-0.2, 0.0, 0.2):
        k.move_to(a, 0.27); k.curve_to(a * 1.2, 0.32, a * 1.4, 0.34, a * 1.4, 0.42); p.ink(0.008, INK, 0.3)
    k.restore(); cloth(); p.ink(0.026)


@stick.extra("tip")
def tip(p, L, P):
    k, x = p.k, P.turn * 0.118
    p.oval(x, 0.098, 0.019, 0.019); k.set_source_rgb(*_rgb("c3202c")); k.fill()
    k.move_to(x + P.turn * 0.02, 0.200); k.line_to(x + P.turn * 0.03, 0.250); p.ink(0.016, "c3202c")
    for s in (-1, 1):
        p.oval(s * 0.285, -0.095, 0.016, 0.024); _fill(p, "e8bb42", 0.009)


@stick.extra("necklace", on="body")
def necklace(p, L, P):
    p.curve([(-0.095, 0.555), (-0.06, 0.475), (0, 0.440), (0.06, 0.475), (0.095, 0.555)]); p.ink(0.030); p.curve([(-0.095, 0.555), (-0.06, 0.475), (0, 0.440), (0.06, 0.475), (0.095, 0.555)]); p.ink(0.016, "e8bb42")
    p.oval(0, 0.425, 0.020, 0.024); _fill(p, "e8bb42", 0.010)


@stick.extra("wig")
def wig(p, L, P):
    """A judge's horsehair wig: rolled curls and two side pieces."""
    k = p.k
    for s in (-1, 1):
        for i in range(4):
            p.oval(s * (0.315 - 0.006 * i), 0.085 - 0.092 * i, 0.062, 0.050); p.soft("eae6da", s * 0.3, -0.3, s * 0.3 + 0.1, 0.2, 0.86, 1.04); k.fill_preserve(); p.ink(0.018)
            k.arc(s * (0.315 - 0.006 * i), 0.085 - 0.092 * i, 0.026, 0, 5); p.ink(0.009, "9a9484")

    def cap():
        k.move_to(-0.335, 0.105); k.curve_to(-0.330, 0.33, -0.18, 0.405, 0, 0.405); k.curve_to(0.18, 0.405, 0.330, 0.33, 0.335, 0.105); k.curve_to(0.20, 0.200, -0.20, 0.200, -0.335, 0.105); k.close_path()
    cap(); p.soft("eae6da", -0.2, 0.1, 0.2, 0.4, 0.86, 1.05); k.fill()
    k.save(); cap(); k.clip()
    for i in range(4):
        for j in range(9):
            p.oval(-0.32 + 0.08 * j + 0.04 * (i % 2), 0.17 + 0.062 * i, 0.034, 0.024); p.ink(0.008, "9a9484", 0.8)
    k.restore(); cap(); p.ink(0.030)


@stick.extra("topi")
def topi(p, L, P):
    """Nepali cap: soft, higher on one side."""
    k = p.k

    def f():
        k.move_to(-0.268, 0.125); k.curve_to(-0.262, 0.24, -0.225, 0.35, -0.16, 0.385); k.curve_to(-0.05, 0.42, 0.10, 0.36, 0.19, 0.335); k.curve_to(0.245, 0.29, 0.262, 0.22, 0.268, 0.125); k.curve_to(0.12, 0.175, -0.12, 0.175, -0.268, 0.125); k.close_path()
    f(); p.soft(L.hat_color, -0.2, 0.13, 0.2, 0.4, 0.8, 1.15); k.fill()
    k.save(); f(); k.clip()
    for i in range(-5, 6):
        for j in range(4):
            x, y = i * 0.054 + 0.027 * (j % 2), 0.19 + 0.055 * j
            k.move_to(x - 0.012, y); k.line_to(x, y + 0.014); k.line_to(x + 0.012, y); k.line_to(x, y - 0.014); k.close_path(); k.set_source_rgb(*_rgb("e9d7a8" if j % 2 else "c8553a")); k.fill()
    k.restore(); f(); p.ink(0.032)


@stick.extra("pagri")
def pagri(p, L, P):
    """Wound cotton turban."""
    k = p.k
    for x, y, a, b, q in ((0, 0.335, 0.215, 0.085, 0.0), (-0.03, 0.262, 0.290, 0.082, 0.16), (0.03, 0.205, 0.312, 0.072, -0.12)):
        p.oval(x, y, a, b, q); p.soft(L.hat_color, -0.2, y - 0.08, 0.2, y + 0.08, 0.82, 1.08); k.fill_preserve(); p.ink(0.024)
        for d in (-0.03, 0.02):
            k.move_to(x - a * 0.8, y + d - a * 0.8 * q); k.curve_to(x - a * 0.3, y + d + 0.02, x + a * 0.3, y + d + 0.02, x + a * 0.8, y + d + a * 0.8 * q); p.ink(0.008, INK, 0.35)


@stick.extra("wrap", on="body")
def wrap(p, L, P):
    """Cloth belt."""
    k = p.k
    k.save(); k.rectangle(-0.212 * L.belly, 0.075, 0.424 * L.belly, 0.085); _fill(p, L.trim, 0.022)
    for y in (0.103, 0.132):
        k.move_to(-0.20 * L.belly, y); k.line_to(0.20 * L.belly, y); p.ink(0.007, INK, 0.4)
    k.restore()


@stick.extra("chador", on="body")
def chador(p, L, P):
    """A plain cotton wrap across the chest against the cold."""
    k = p.k
    q = [(-0.215, 0.44), (-0.10, 0.585), (0.10, 0.585), (0.225, 0.46), (0.240, 0.24), (0.19, 0.13), (-0.02, 0.20), (-0.20, 0.30)]
    p.curve(q, True); p.soft(L.trim, -0.2, 0.1, 0.2, 0.6); k.fill_preserve(); p.ink(0.028)
    for a, b in (((-0.17, 0.42), (0.19, 0.20)), ((-0.12, 0.51), (0.21, 0.31)), ((-0.02, 0.56), (0.21, 0.42))):
        k.move_to(*a); k.curve_to(a[0] + 0.12, a[1] - 0.10, b[0] - 0.10, b[1] + 0.02, *b); p.ink(0.010, INK, 0.4)


# ---- things in the hand -------------------------------------------------------------------------------------------
@stick.hold("mashal")
def mashal(p, x, y, P):
    k = p.k
    k.move_to(x - 0.01, y - 0.24); k.line_to(x + 0.015, y + 0.28); p.ink(0.052); k.move_to(x - 0.01, y - 0.24); k.line_to(x + 0.015, y + 0.28); p.ink(0.030, "8a5a34")
    k.rectangle(x - 0.036, y + 0.235, 0.10, 0.105); _fill(p, "6b4a36", 0.018)
    for i in range(3):
        k.move_to(x - 0.034, y + 0.26 + i * 0.028); k.line_to(x + 0.062, y + 0.272 + i * 0.028); p.ink(0.008, INK, 0.7)
    g = stick.cr.RadialGradient(x + 0.015, y + 0.44, 0.02, x + 0.015, y + 0.44, 0.30); g.add_color_stop_rgba(0, 1, 0.66, 0.2, 0.42); g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0); k.set_source(g); k.arc(x + 0.015, y + 0.44, 0.30, 0, 7); k.fill()
    for s, c in ((1.0, "ee6a1f"), (0.70, "f9a72b"), (0.40, "ffe88a")):
        a, b = x + 0.015, y + 0.335
        k.move_to(a - 0.075 * s, b + 0.03 * s); k.curve_to(a - 0.115 * s, b + 0.13 * s, a - 0.02 * s, b + 0.17 * s, a - 0.022 * s, b + 0.31 * s); k.curve_to(a + 0.045 * s, b + 0.24 * s, a + 0.055 * s, b + 0.19 * s, a + 0.052 * s, b + 0.15 * s); k.curve_to(a + 0.115 * s, b + 0.13 * s, a + 0.09 * s, b + 0.03 * s, a, b); k.close_path()
        k.set_source_rgb(*_rgb(c)); k.fill()


@stick.hold("lathi")
def lathi(p, x, y, P):
    k = p.k
    k.move_to(x + 0.02, 0.0); k.line_to(x - 0.012, y + 0.34); p.ink(0.056); k.move_to(x + 0.02, 0.0); k.line_to(x - 0.012, y + 0.34); p.ink(0.034, "b98a4e")
    for i in range(1, 6):
        u = i / 6; k.move_to(x + 0.004 - 0.032 * u + 0.0, (y + 0.34) * u); k.line_to(x + 0.036 - 0.032 * u, (y + 0.34) * u); p.ink(0.010, INK, 0.6)
    p.oval(x, y, 0.037, 0.037); k.set_source_rgb(*_rgb(INK)); k.fill()


@stick.hold("lantern")
def lantern(p, x, y, P):
    k = p.k
    k.arc(x, y - 0.075, 0.075, 0, pi); p.ink(0.014)
    g = stick.cr.RadialGradient(x, y - 0.19, 0.02, x, y - 0.19, 0.24); g.add_color_stop_rgba(0, 1, 0.8, 0.35, 0.5); g.add_color_stop_rgba(1, 1, 0.7, 0.3, 0); k.set_source(g); k.arc(x, y - 0.19, 0.24, 0, 7); k.fill()
    k.rectangle(x - 0.038, y - 0.100, 0.076, 0.034); _fill(p, "4b5058", 0.014)
    p.oval(x, y - 0.175, 0.058, 0.080); _fill(p, "fff0c0", 0.014)
    k.move_to(x - 0.018, y - 0.215); k.curve_to(x - 0.03, y - 0.17, x - 0.004, y - 0.16, x, y - 0.125); k.curve_to(x + 0.012, y - 0.16, x + 0.03, y - 0.18, x + 0.016, y - 0.215); k.close_path(); k.set_source_rgb(*_rgb("f49a2a")); k.fill()
    k.rectangle(x - 0.060, y - 0.305, 0.120, 0.062); _fill(p, "4b5058", 0.016)
    for s in (-1, 1):
        k.move_to(x + s * 0.070, y - 0.085); k.line_to(x + s * 0.066, y - 0.27); p.ink(0.012)


@stick.hold("telegram")
def telegram(p, x, y, P):
    k = p.k
    k.save(); k.translate(x, y + 0.03); k.rotate(0.12); k.rectangle(-0.095, -0.03, 0.19, 0.135); _fill(p, "ead9a6", 0.016)
    k.move_to(-0.07, 0.078); k.line_to(0.07, 0.078); p.ink(0.016, "7a3b2a")
    for i in range(3):
        k.move_to(-0.07, 0.050 - i * 0.024); k.line_to(0.065 - 0.04 * (i == 2), 0.050 - i * 0.024); p.ink(0.008, INK, 0.7)
    k.restore()


@stick.hold("doctor_bag")
def doctor_bag(p, x, y, P):
    k = p.k
    k.arc(x, y - 0.045, 0.045, 0, pi); p.ink(0.020)
    k.move_to(x - 0.10, y - 0.06); k.line_to(x + 0.10, y - 0.06); k.curve_to(x + 0.14, y - 0.12, x + 0.15, y - 0.18, x + 0.145, y - 0.235); k.line_to(x - 0.145, y - 0.235); k.curve_to(x - 0.15, y - 0.18, x - 0.14, y - 0.12, x - 0.10, y - 0.06); k.close_path()
    p.soft("5a3524", x - 0.1, y - 0.23, x + 0.1, y - 0.06, 0.8, 1.4); k.fill_preserve(); p.ink(0.022)
    k.move_to(x - 0.105, y - 0.085); k.line_to(x + 0.105, y - 0.085); p.ink(0.012, "d9a83c"); k.rectangle(x - 0.018, y - 0.105, 0.036, 0.034); _fill(p, "e2b23c", 0.009)


FAIR, REDDISH, KATA = "f8dcb9", "5c2e19", "a8763a"  # fair, reddish hair, light brown eyes: how the witnesses described him
rows = {
    "prince": dict(skin=FAIR, hair=REDDISH, iris=KATA, wear="panjabi", top="fbf5e6", low="dhuti", low_color="fdfaf1", low_line="8e1f2f", trim="7c1f35", streak="e6b84a", beard="moustache", beard_color=REDDISH, shoes="4a2a1c", size=1.03, extra=["shawl"]),
    "sannyasi": dict(skin="d0c7c0", hair="70452e", iris=KATA, style="jata", wear="bare", low="langot", low_color="c96f35", beard="long", beard_color="7a4a30", size=1.05, belly=1.05, extra=["ash", "ash_body", "lotus", "scar"]),
    "claimant": dict(skin=FAIR, hair=REDDISH, iris=KATA, style="long", wear="panjabi", top="ece4d0", low="dhuti", low_color="f7f2e4", low_line="4a5a3c", trim="b9a27c", streak="7d5a34", beard="long", beard_color=REDDISH, shoes="4a2a1c", size=1.05, belly=1.12, extra=["shawl"]),
    "wife": dict(skin="fbe0c4", hair="1c1413", style="bun", wear="saree", top="c3202c", low_color="fff8ea", trim="c3202c", hat_color="fff8ea", lashes=True, lips="c4414c", shoes="b3303a", size=0.93, belly=0.92, extra=["ghomta", "tip", "necklace"]),
    "widow": dict(skin="fbe0c4", hair="2a2120", style="bun", wear="saree", top="d9d5ca", low_color="f6f4ee", trim="cfcabc", hat_color="f6f4ee", lashes=True, lips="c08074", size=0.93, belly=0.95, extra=["ghomta"]),
    "sister": dict(skin=FAIR, hair=REDDISH, iris=KATA, style="bun", wear="saree", top="2f5d50", low_color="eadfb8", trim="2f5d50", hat_color="eadfb8", lashes=True, lips="b85a50", shoes="6b4a2f", size=0.95, belly=1.0, extra=["ghomta"]),
    "satyendra": dict(skin="eec49a", hair="17110f", wear="suit", top="33363f", low="dhuti", low_color="faf6ea", low_line="22252e", trim="5a6474", glasses="round", beard="moustache", beard_color="17110f", shoes="17181d"),
    "doctor": dict(skin="dda878", hair="5b5652", wear="shirt", top="7b6a55", low="dhuti", low_color="f6f0e0", low_line="6d5c48", beard="moustache", beard_color="5b5652", belly=1.22, shoes="3a2417", size=0.98, extra=["wrap"], trim="a08a6c"),
    "mashalchi": dict(skin="b57a4c", hair="17110f", style="messy", wear="genji", top="d9cfb6", low="dhuti", low_color="cbbb98", low_line="8c7a58", trim="6e5a46", beard="stubble", extra=["chador"]),
    "porter": dict(skin="d6a06c", hair="17110f", wear="layers", top="4a4038", trim="6c5c4c", low="none", shoes="5a4030", hat_color="7c2f3a", size=0.95, extra=["topi", "wrap"]),
    "proja": dict(skin="a96f45", hair="d8d4ca", style="bald", wear="genji", top="efe8d6", low="lungi", low_color="49657a", low_line="d8c79a", scarf="b8452f", beard="full", beard_color="e6e2d8", size=0.98),
    "mahut": dict(skin="8f5a38", hair="17110f", wear="shirt", top="a3532c", low="dhuti", low_color="e7dcc0", low_line="a3532c", trim="d9a83c", beard="moustache", hat_color="d8a02f", size=0.97, extra=["pagri", "wrap"]),
    "villager": dict(skin="b98052", hair="17110f", style="curly", wear="bare", low="dhuti", low_color="ded2b4", low_line="7a5c3a", scarf="d9842b"),
    "judge_dhaka": dict(skin="c98f60", hair="3a3532", wear="gown", top="1d1f27", glasses="round", beard="moustache", beard_color="3a3532", shoes="17181d"),
    "judge_kolkata": dict(skin="d8a272", hair="3a3532", style="none", wear="gown", top="2a2430", shoes="17181d", belly=1.12, extra=["wig"]),
    "judge_london": dict(skin="f8d3bd", hair="dcd8d0", wear="suit", top="3b4254", trim="6d2530", glasses="round", shoes="17181d", size=1.04),
}
for n, r in rows.items():
    stick.CAST[n] = stick.look(n, dict(r))
