"""The five names, the thief and Inspector Sadia. All invented."""
from math import pi, sin, cos
from stickman import stick, extras  # noqa: F401
from stickman.stick import INK, hold, extra, _rgb as RGB, _shade

SKIN = "fbe3c6"
NEW = dict(
    chor=dict(skin="f3d2ac", style="messy", hair="241c1b", wear="suit", top="2f3a57", trim="c8322f", low="lungi", low_color="b5482f", low_line="f2d79a", beard="moustache", belly=1.0, shoes="7a4a2a", extra=["headset", "idcard"]),
    rakib=dict(size=0.96, skin="f0c69c", style="curly", hair="2a1f1c", wear="layers", top="d98a2b", trim="8c4a1c", belly=1.12, shoes="f4f1e8"),
    nusrat=dict(size=0.93, skin="fde0c8", style="long", hair="4a2a22", streak="c98a5a", wear="kameez", top="f08fb0", trim="fff0d8", lashes=True, lips="d8385e", belly=0.94, shoes="d8385e", extra=["earring", "bow"]),
    tanvir=dict(size=1.1, skin="eec49a", style="spiky", hair="2b2322", wear="hoodie", top="7d93a8", trim="e8a23a", beard="stubble", belly=0.98, shoes="c8322f", extra=["patch"]),
    mim=dict(size=0.84, skin="fde2cc", style="long", hair="6a3d2a", streak="d99a6a", wear="pyjama", top="8f9be0", trim="fff3c4", lashes=True, lips="e58a94", belly=0.98, extra=["sleepmask"]),
    sadia=dict(size=0.92, skin="fbdcbc", style="braid", hair="251a1c", streak="6a4a48", wear="kameez", top="158f8c", trim="f2c04a", lashes=True, lips="c23a4a", belly=0.95, shoes="c9962c", extra=["apron", "earring"]),
    inspector=dict(size=0.95, skin="fbdcbc", style="braid", hair="251a1c", streak="6a4a48", wear="police", top="4d6b8a", trim="e2b23c", hat="police", hat_color="23395b", lashes=True, lips="c23a4a", belly=1.0, shoes="1d1a1c", extra=["stars", "earring"]),
    rahim=dict(size=1.12, like="police", belly=1.32), karim=dict(like="police", belly=0.98, beard="", skin="e6b98c"),
)


@extra("headset")
def headset(p, L, P):
    k, T = p.k, P.turn
    s = -1 if T >= 0 else 1
    k.move_to(-0.285, 0.05); k.curve_to(-0.30, 0.42, 0.30, 0.42, 0.285, 0.05); p.ink(0.046); k.move_to(-0.285, 0.05); k.curve_to(-0.30, 0.42, 0.30, 0.42, 0.285, 0.05); p.ink(0.022, "59606b")
    p.oval(s * 0.285, -0.005, 0.062, 0.088); p.soft("3a414d", -0.3, -0.1, 0.3, 0.1, 0.8, 1.6); k.fill_preserve(); p.ink(0.024)
    x = T * 0.13
    k.move_to(s * 0.285, -0.06); k.curve_to(s * 0.26, -0.235, x + s * 0.13, -0.225, x + s * 0.075, -0.185); p.ink(0.018)
    p.oval(x + s * 0.070, -0.182, 0.026, 0.020); k.set_source_rgb(*RGB("c8322f")); k.fill_preserve(); p.ink(0.010)


@extra("idcard", on="body")
def idcard(p, L, P):
    k, x = p.k, 0.115 + P.turn * 0.02
    k.move_to(x - 0.05, 0.40); k.line_to(x, 0.245); k.line_to(x + 0.035, 0.40); p.ink(0.013, "2f7fc4")
    k.rectangle(x - 0.052, 0.115, 0.104, 0.135); k.set_source_rgb(1, 1, 1); k.fill_preserve(); p.ink(0.013)
    k.rectangle(x - 0.052, 0.212, 0.104, 0.038); k.set_source_rgb(*RGB("2f7fc4")); k.fill()
    p.oval(x - 0.022, 0.172, 0.019, 0.023); k.set_source_rgb(*RGB("e9b98a")); k.fill()
    for y in (0.185, 0.165, 0.135):
        k.move_to(x + (0.008 if y > 0.14 else -0.036), y); k.line_to(x + 0.040, y); p.ink(0.007, "8a8f98")


@extra("earring")
def earring(p, L, P):
    k = p.k
    for s in ((-1, 1) if abs(P.turn) <= 0.25 else ((-1 if P.turn > 0 else 1),)):
        k.move_to(s * 0.300, -0.075); k.line_to(s * 0.302, -0.105); p.ink(0.010, "c9962c"); p.oval(s * 0.303, -0.128, 0.024, 0.026); k.set_source_rgb(*RGB("f2c230")); k.fill_preserve(); p.ink(0.010)


@extra("bow")
def bow(p, L, P):
    k = p.k
    k.translate(0.155, 0.235); k.rotate(-0.55)
    for s in (-1, 1):
        k.move_to(0, 0); k.curve_to(s * 0.05, 0.075, s * 0.13, 0.065, s * 0.115, 0); k.curve_to(s * 0.13, -0.065, s * 0.05, -0.075, 0, 0); k.close_path(); p.soft("ffb23e", -0.1, -0.06, 0.1, 0.06); k.fill_preserve(); p.ink(0.018)
    p.oval(0, 0, 0.026, 0.028); k.set_source_rgb(*RGB("e88a1a")); k.fill_preserve(); p.ink(0.014)


@extra("patch", on="body")
def patch(p, L, P):
    k = p.k
    k.save(); k.translate(-0.075, 0.13); k.rotate(0.15)
    k.rectangle(-0.045, -0.040, 0.090, 0.080); k.set_source_rgb(*RGB("d99a5a")); k.fill_preserve(); p.ink(0.010); k.set_dash([0.012, 0.012]); k.rectangle(-0.054, -0.049, 0.108, 0.098); p.ink(0.008, "8a5a2c"); k.set_dash([]); k.restore()


@extra("sleepmask")
def sleepmask(p, L, P):
    k, x = p.k, P.turn * 0.05
    k.save(); k.translate(x, 0.215); k.rotate(-0.08)
    p.curve([(-0.215, 0.012), (-0.12, 0.062), (0, 0.045), (0.12, 0.062), (0.215, 0.012), (0.13, -0.050), (0.03, -0.018), (-0.03, -0.018), (-0.13, -0.050)], True); p.soft("7a5bbf", -0.2, -0.05, 0.2, 0.06); k.fill_preserve(); p.ink(0.020)
    for s in (-1, 1):
        k.move_to(s * 0.150, 0.004); k.curve_to(s * 0.125, -0.022, s * 0.085, -0.022, s * 0.060, 0.004); p.ink(0.011, "ffffff")
    k.restore()


@extra("apron", on="body")
def apron(p, L, P):
    k, x = p.k, P.turn * 0.03
    k.move_to(x - 0.115, 0.285); k.line_to(x + 0.115, 0.285); k.curve_to(x + 0.13, 0.16, x + 0.205, 0.10, x + 0.215, -0.03); k.line_to(x + 0.205, -0.255); k.line_to(x - 0.205, -0.255); k.line_to(x - 0.215, -0.03); k.curve_to(x - 0.205, 0.10, x - 0.13, 0.16, x - 0.115, 0.285); k.close_path()
    p.soft("fff3dc", -0.2, -0.25, 0.2, 0.3, 0.88, 1.02); k.fill_preserve(); p.ink(0.020)
    for i in range(5):
        for j in range(3):
            p.oval(x - 0.15 + 0.075 * i, -0.215 + 0.21 * j / 1.6 + (0.03 if i % 2 else 0), 0.011, 0.011); k.set_source_rgb(*RGB("e8604a")); k.fill()
    k.move_to(x - 0.085, -0.02); k.line_to(x + 0.085, -0.02); k.line_to(x + 0.070, -0.125); k.line_to(x - 0.070, -0.125); k.close_path(); k.set_source_rgb(*RGB("ffe1b0")); k.fill_preserve(); p.ink(0.012)
    k.move_to(x - 0.21, 0.055); k.line_to(x + 0.21, 0.055); p.ink(0.024, "e8604a")


@extra("stars", on="body")
def stars(p, L, P):
    k = p.k
    for s in (-1, 1):
        for i in range(2):
            x, y = s * (0.120 + 0.042 * i), 0.375 - 0.020 * i
            for j in range(10):
                r = 0.020 if j % 2 == 0 else 0.009; a = pi / 2 + j * pi / 5
                (k.line_to if j else k.move_to)(x + r * cos(a), y + r * sin(a))
            k.close_path(); k.set_source_rgb(*RGB("f2c94a")); k.fill_preserve(); p.ink(0.006)
    k.rectangle(-0.150, 0.225, 0.105, 0.032); k.set_source_rgb(*RGB("16181f")); k.fill_preserve(); p.ink(0.008)
    k.move_to(-0.140, 0.241); k.line_to(-0.058, 0.241); p.ink(0.009, "ffffff")


# ---- things in the hand ---------------------------------------------------------------------------------------------
def phone(p, x, y, c="20242c", glow="9fe0ff", r=0.0, back=False):
    k = p.k
    k.save(); k.translate(x, y); k.rotate(r)
    k.rectangle(-0.043, -0.035, 0.086, 0.170); k.set_source_rgb(*RGB(c)); k.fill_preserve(); p.ink(0.020)
    if back:
        p.oval(-0.018, 0.105, 0.011, 0.011); k.set_source_rgb(*RGB("8a93a0")); k.fill()
    else:
        k.rectangle(-0.032, -0.018, 0.064, 0.134); k.set_source_rgb(*RGB(glow)); k.fill()
    k.restore()


@hold("call")
def call(p, x, y, P):
    phone(p, x - 0.01, y - 0.01, "20242c", r=0.12, back=True)


@hold("type")
def type_(p, x, y, P):
    phone(p, x, y + 0.01, "d64f86", "fff0f6", r=0.10)
    k = p.k
    k.rectangle(x - 0.030, y + 0.060, 0.050, 0.036); k.set_source_rgb(*RGB("2f7fc4")); k.fill()


@hold("notebook")
def notebook(p, x, y, P):
    k = p.k
    k.save(); k.translate(x, y); k.rotate(0.06)
    k.rectangle(-0.13, -0.05, 0.26, 0.33); k.set_source_rgb(*RGB("8c2f26")); k.fill_preserve(); p.ink(0.022)
    k.rectangle(-0.11, -0.035, 0.22, 0.30); k.set_source_rgb(*RGB("fff6dc")); k.fill()
    for i in range(5):
        k.move_to(-0.075, 0.225 - 0.052 * i); k.line_to(0.045 + 0.03 * (i % 2), 0.225 - 0.052 * i); p.ink(0.012, "27303c" if i < 4 else "c8322f")
    k.restore()


@hold("ladle")
def ladle(p, x, y, P):
    k = p.k
    k.move_to(x, y - 0.03); k.line_to(x + 0.05, y + 0.27); p.ink(0.034); k.move_to(x, y - 0.03); k.line_to(x + 0.05, y + 0.27); p.ink(0.016, "c9ced2")
    p.oval(x + 0.058, y + 0.305, 0.052, 0.040, 0.2); p.soft("c9ced2", x, y + 0.27, x + 0.1, y + 0.34, 0.7, 1.15); k.fill_preserve(); p.ink(0.016)


@hold("wallet")
def wallet(p, x, y, P):
    """An empty wallet turned upside down, with one coin and a moth."""
    k = p.k
    k.save(); k.translate(x, y); k.rotate(-0.1)
    k.rectangle(-0.10, -0.075, 0.20, 0.115); p.soft("7a4a2a", -0.1, -0.07, 0.1, 0.04); k.fill_preserve(); p.ink(0.020); k.move_to(-0.10, -0.02); k.line_to(0.10, -0.02); p.ink(0.010); k.restore()
    p.oval(x + 0.04, y - 0.155, 0.020, 0.020); k.set_source_rgb(*RGB("d9b23a")); k.fill_preserve(); p.ink(0.010)


@hold("cuffs")
def cuffs(p, x, y, P):
    k = p.k
    for s in (-1, 1):
        p.oval(x + s * 0.052, y - 0.075 - 0.02 * s, 0.040, 0.044); p.ink(0.026); p.oval(x + s * 0.052, y - 0.075 - 0.02 * s, 0.040, 0.044); p.ink(0.012, "cfd6dc")
    k.move_to(x - 0.018, y - 0.055); k.line_to(x + 0.018, y - 0.090); p.ink(0.014, "8d959c")


for n, row in NEW.items():
    stick.CAST[n] = stick.look(n, dict(row))
