"""An empty all-night diner on a wet street: one booth under a big window, a door left open to the rain, a counter, and a red hotel sign across the road."""
import math
import os

import numpy as np

from stickman.live.scene import GLASS, Place

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "video-2", "code", "fonts", "Anton-Regular.ttf")
X0, X1, Y0, WALL, TOP = -3.7, 4.3, -3.3, 2.6, 2.95           # the room; the street begins behind WALL
WIN, DOOR = (-1.15, 1.35, .98, 2.38), (-2.92, -1.96, 2.20)     # window: left, right, sill, head; door: left, right, head
TABLE, SEAT = .76, .47
FACE = (math.pi / 2, 0, 0)


def make():
    p = Place(7, HERE, FONT)
    m, B = p.mat, p.B
    p.tiles("floor", (.72, .72, .68), (.035, .045, .055), .30, .22)
    m("wall", (.10, .235, .245), .62, bump=((3, .3, .02), (60, .2, .002)), col2=(.075, .19, .205), vscale=.7)
    m("low", (.55, .56, .54), .42, bump=((30, .15, .002),), col2=(.48, .50, .49), vscale=1.2)
    m("ceil", (.30, .33, .34), .85, bump=((40, .3, .003),), col2=(.25, .28, .29), vscale=1)
    m("steel", (.62, .65, .68), .20, 1, bump=((30, .05, .001),))
    m("frame", (.30, .32, .35), .34, 1, bump=((30, .06, .002),))
    m("red", (.40, .022, .030), .30, bump=((26, .22, .004), (90, .2, .001)), col2=(.33, .016, .024), vscale=1.6)
    m("cream", (.70, .69, .64), .32, bump=((60, .1, .001),))
    m("top", (.66, .69, .68), .20, bump=((90, .1, .0006),), col2=(.58, .62, .62), vscale=8)
    m("dark", (.035, .040, .048), .45, .4)
    m("rubber", (.03, .032, .036), .8)
    m("glass", (0, 0, 0), .02, kind=GLASS)
    m("asph", (.045, .048, .055), .62, bump=((40, .6, .008), (140, .5, .004)), col2=(.028, .030, .036), vscale=.35, spread=(.35, .7), wet=.55)
    m("slab", (.22, .22, .225), .70, bump=((30, .3, .005), (90, .3, .002)), col2=(.13, .13, .14), vscale=1.1, wet=.35)
    p.bricks("brickA", (.17, .085, .075), (.12, .065, .06), (.10, .10, .10), .25, .085, .8, .012)
    p.bricks("brickB", (.12, .13, .15), (.09, .10, .115), (.07, .07, .075), .25, .085, .8, .012)
    m("stone", (.22, .23, .25), .75, bump=((14, .3, .01),), col2=(.16, .17, .19), vscale=1)
    m("tube", (1, 1, 1), emit=(1, .88, .68), strength=7)
    m("bulb", (1, 1, 1), emit=(1, .80, .52), strength=10)
    m("neon", (1, .1, .1), emit=(1, .025, .035), strength=1.9)
    m("neon2", (.1, 1, 1), emit=(.05, .70, .95), strength=1.3)
    m("menu", (.045, .055, .065), .5)
    m("chalk", (1, 1, 1), emit=(1, .92, .78), strength=.75)
    m("hand", (.55, .03, .03), .4)
    m("ink", (.03, .03, .04), .6)
    m("w1", (1, 1, 1), emit=(1, .60, .27), strength=.62)
    m("w2", (1, 1, 1), emit=(.45, .65, 1), strength=.35)
    m("w0", (.02, .025, .035), .12)
    m("green", (.03, .16, .10), .5)
    m("sauce", (.55, .02, .02), .25)
    m("must", (.75, .50, .03), .25)
    # ── the room
    B(X0, Y0, -.12, X1, WALL, 0, "floor", 0)
    B(X0, Y0, TOP, X1, WALL, TOP + .1, "ceil", 0)
    B(X0, Y0 - .1, 0, X1, Y0, .86, "low", 0)                                  # the far wall, the counter and the board: seen from the street
    B(X0, Y0 - .1, .86, X1, Y0, TOP, "wall", 0)
    B(-2.9, -2.75, 0, 2.6, -2.25, 1.0, "low", .01)
    B(-2.95, -2.80, 1.0, 2.65, -2.18, 1.05, "steel", .01)
    B(-1.5, Y0, 1.55, 1.7, Y0 + .04, 2.35, "menu", .01)
    p.words("COFFEE   PIE", .22, (.1, Y0 + .05, 2.04), "chalk", BACK, .01)
    p.words("OPEN ALL NIGHT", .17, (.1, Y0 + .05, 1.72), "chalk", BACK, .01)
    a, b, z0, z1 = WIN
    d0, d1, dh = DOOR

    def wall(x0, x1, lo, hi):
        """A piece of the back wall: light panelling below, a steel rail, teal above."""
        for q0, q1, k in ((lo, min(hi, .86), "low"), (max(lo, .86), hi, "wall")):
            if q1 - q0 > .01:
                B(x0, WALL, q0, x1, WALL + .16, q1, k, 0)
        if lo < .8:
            B(x0, WALL - .018, .84, x1, WALL + .01, .885, "steel", .006)
            B(x0, WALL - .02, 0, x1, WALL + .01, .11, "dark", .004)
            for i in range(int((x1 - x0) / .155)):
                B(x0 + .05 + i * .155, WALL - .008, .16, x0 + .062 + i * .155, WALL + .01, .80, "steel", 0)
    wall(X0, d0, 0, TOP)
    wall(d0, d1, dh, TOP)
    wall(d1, a, 0, TOP)
    wall(a, b, 0, z0)
    wall(a, b, z1, TOP)
    wall(b, X1, 0, TOP)
    for x in (X0 - .1, X1):
        B(x, Y0, 0, x + .1, WALL, .86, "low", 0)
        B(x, Y0, .86, x + .1, WALL, TOP, "wall", 0)
    B(X0, WALL - .05, TOP - .10, X1, WALL, TOP, "steel", .01)
    # window: steel frame, one thin upright, sill
    for q in ((a - .05, z0 - .05, b + .05, z0), (a - .05, z1, b + .05, z1 + .05), (a - .05, z0, a, z1), (b, z0, b + .05, z1)):
        B(q[0], WALL - .03, q[1], q[2], WALL + .12, q[3], "steel", .008)
    B(a, WALL + .06, z0, b, WALL + .07, z1, "glass", 0)
    B(a - .08, WALL - .10, z0 - .06, b + .08, WALL, z0 - .03, "steel", .008)
    # door: the frame, and the glass leaf standing open into the room
    for q in ((d0 - .06, 0, d0, dh), (d1, 0, d1 + .06, dh), (d0 - .06, dh, d1 + .06, dh + .06)):
        B(q[0], WALL - .03, q[1], q[2], WALL + .14, q[3], "steel", .008)
    y1, w = WALL - .04, d1 - d0 - .03
    for q in ((y1 - w, .02, y1, .22), (y1 - w, dh - .10, y1, dh - .01), (y1 - w, .02, y1 - w + .08, dh - .01), (y1 - .08, .02, y1, dh - .01)):
        B(d0 - .02, q[0], q[1], d0 + .025, q[2], q[3], "frame", .006)
    B(d0, y1 - w + .08, .22, d0 + .008, y1 - .08, dh - .10, "glass", 0)
    p.cyl((d0 + .075, y1 - w + .12, 1.05), .013, .42, "steel")
    B(d0 + .1, 1.55, .0, d1 + .15, 2.5, .014, "rubber", .004)                     # door mat
    # clock: midnight
    cx, cz = (d1 + a) / 2 + .02, 1.98
    p.cyl((cx, WALL - .03, cz), .185, .06, "steel", FACE)
    p.cyl((cx, WALL - .062, cz), .165, .012, "cream", FACE)
    for i in range(12):
        q = i * math.pi / 6
        p.cyl((cx + .135 * math.sin(q), WALL - .070, cz + .135 * math.cos(q)), .010 if i % 3 else .016, .006, "ink", FACE, seg=10)
    B(cx - .008, WALL - .076, cz - .02, cx + .006, WALL - .071, cz + .118, "ink", 0)
    B(cx - .002, WALL - .081, cz - .02, cx + .010, WALL - .077, cz + .085, "hand", 0)
    # ── the booth
    for s in (-1, 1):
        x = lambda u, v: (min(s * (u - .11), s * (v - .11)), max(s * (u - .11), s * (v - .11)))
        u = x(.50, 1.02)
        B(u[0], .98, .03, u[1], 2.52, .30, "dark", .01)
        B(u[0], .96, .30, u[1], 2.54, SEAT, "red", .055)
        u = x(.93, 1.06)
        B(u[0], .96, .32, u[1], 2.54, 1.10, "red", .05)
        for i in range(8):                                                        # stitched channels in the back
            y = 1.10 + i * .185
            u = x(.905, .94)
            B(u[0], y - .085, .50, u[1], y + .085, 1.04, "red", .017)
        u = x(1.03, 1.09)
        B(u[0], .97, .0, u[1], 2.55, 1.06, "cream", .01)
        B(x(.92, 1.10)[0], .95, 1.10, x(.92, 1.10)[1], 2.55, 1.125, "steel", .01)
    B(-.285, .98, TABLE - .045, .285, 2.52, TABLE, "top", .012)
    B(-.295, .97, TABLE - .040, .295, 2.53, TABLE - .008, "steel", .010)
    p.cyl((0, 1.45, .36), .035, .70, "steel")
    p.cyl((0, 1.45, .015), .22, .03, "steel")
    # on the table, by the window: napkins, sauces, sugar
    B(-.07, 2.30, TABLE, .07, 2.42, TABLE + .16, "steel", .012)
    B(-.055, 2.295, TABLE + .03, .055, 2.30, TABLE + .13, "cream", 0)
    for x, k in ((-.17, "sauce"), (.17, "must")):
        p.cyl((x, 2.36, TABLE + .075), .030, .15, k)
        p.cyl((x, 2.36, TABLE + .185), .022, .07, k, r2=.006)
    p.cyl((.25, 2.36, TABLE + .05), .028, .10, "cream")
    p.cyl((.25, 2.36, TABLE + .112), .029, .025, "steel", r2=.018)
    # the lamp over it
    p.cyl((0, 1.55, 2.42), .007, 1.06, "dark")
    p.cyl((0, 1.55, 1.93), .235, .17, "red", r2=.06, caps=False)
    p.cyl((0, 1.55, 1.925), .225, .16, "cream", r2=.055, caps=False)
    p.cyl((0, 1.55, 2.03), .055, .06, "steel")
    p.ball((0, 1.55, 1.90), .055, "bulb")
    # ── the counter
    c0, c1 = 1.98, X1
    B(c0, 1.20, .10, c1, 1.72, 1.00, "red", .01)
    B(c0 + .03, 1.24, 0, c1, 1.70, .10, "dark", 0)
    for z in (.22, .50, .78):
        B(c0 - .012, 1.185, z, c1, 1.21, z + .035, "steel", .005)
    B(c0 - .06, 1.12, 1.00, c1, 1.78, 1.05, "top", .012)
    B(c0 - .065, 1.115, 1.006, c1, 1.785, 1.044, "steel", .008)
    for x in (2.35, 3.05, 3.75):
        p.cyl((x, .72, .36), .032, .70, "steel")
        p.cyl((x, .72, .015), .19, .03, "steel")
        p.cyl((x, .72, .715), .185, .035, "steel")
        p.cyl((x, .72, .765), .19, .075, "red")
        p.T([(x + .15 * math.cos(q), .72 + .15 * math.sin(q), .27) for q in np.linspace(0, 6.283, 20)[:-1]], .010, "steel", True)
    B(c0 + .1, 2.18, 0, c1, WALL, .92, "steel", .01)                               # back bar
    B(2.55, 2.24, .92, 3.05, 2.54, 1.42, "steel", .02)                             # coffee machine
    B(2.60, 2.225, 1.24, 3.00, 2.25, 1.38, "dark", .006)
    for x in (2.68, 2.92):
        p.cyl((x, 2.18, 1.00), .062, .12, "dark", r2=.05)
        p.ball((x + .11, 2.235, 1.31), .012, "neon")
    B(2.55, 2.10, .92, 3.05, 2.24, .94, "dark", .004)
    for i in range(7):
        p.cyl((3.25 + i * .10, 2.40, .97), .040, .095, "cream", r2=.034)
        if i < 6:
            p.cyl((3.30 + i * .10, 2.40, 1.066), .040, .095, "cream", r2=.034)
    p.cyl((2.30, 1.45, 1.10), .012, .10, "steel")                                  # cake stand
    p.cyl((2.30, 1.45, 1.155), .15, .014, "steel")
    p.cyl((2.30, 1.45, 1.20), .115, .07, "sauce", r2=.10)
    p.cyl((2.30, 1.45, 1.245), .105, .02, "cream", r2=.09)
    B(2.95, 1.40, 1.05, 3.09, 1.52, 1.21, "steel", .012)
    p.cyl((3.35, 1.45, 1.125), .030, .15, "sauce")
    # menu board
    B(2.0, WALL - .06, 1.62, 3.95, WALL, 2.30, "steel", .01)
    B(2.03, WALL - .066, 1.65, 3.92, WALL - .05, 2.27, "menu", 0)
    p.words("TODAY", .12, (2.14, WALL - .070, 2.10), "neon", FACE, .003, align="LEFT")
    for i, (n, c) in enumerate((("COFFEE", "1.00"), ("EGGS & TOAST", "4.50"), ("BURGER", "6.00"), ("CHERRY PIE", "3.50"))):
        p.words(n, .082, (2.14, WALL - .070, 1.975 - i * .098), "chalk", FACE, .003, align="LEFT")
        p.words(c, .082, (3.80, WALL - .070, 1.975 - i * .098), "chalk", FACE, .003, align="RIGHT")
    p.words("OPEN ALL NIGHT", .20, (2.98, WALL - .05, 2.46), "neon", FACE, .012, sp=1.12)
    # neon lines round the room, a jukebox in the corner
    p.T([(X0 + .02, WALL - .06, 2.62), (1.70, WALL - .06, 2.62)], .010, "neon", res=5)
    p.T([(X0 + .02, WALL - .06, 2.68), (1.70, WALL - .06, 2.68)], .008, "neon2", res=5)
    B(-3.62, 2.05, 0, -3.10, 2.55, 1.02, "red", .03)
    p.cyl((-3.36, 2.30, 1.02), .26, .50, "red", FACE)
    B(-3.55, 2.035, .62, -3.17, 2.05, 1.02, "w1", 0)
    for i in range(4):
        B(-3.53, 2.028, .67 + i * .085, -3.19, 2.036, .72 + i * .085, "ink", 0)
    for r, k in ((.225, "neon2"), (.19, "w1")):
        p.T([(-3.36 - r, 2.03, .12)] + [(-3.36 - r * math.cos(q), 2.03, 1.02 + r * math.sin(q)) for q in np.linspace(0, math.pi, 14)] + [(-3.36 + r, 2.03, .12)], .013, k, res=5)
    for i in range(5):
        B(-3.52 + i * .068, 2.03, .16, -3.49 + i * .068, 2.045, .54, "steel", .003)
    # ceiling lights
    for x in (-2.4, 3.0):
        B(x - .62, .55, TOP - .05, x + .62, .75, TOP, "steel", .006)
        B(x - .58, .58, TOP - .058, x + .58, .72, TOP - .045, "tube", 0)
    # ── the street
    B(-16, WALL + .16, -.16, 16, 4.9, -.04, "slab", 0)
    for i in range(-10, 11):
        B(i * 1.5 - .006, WALL + .2, -.045, i * 1.5 + .006, 4.75, -.036, "dark", 0)
    B(-16, 4.75, -.2, 16, 4.92, -.03, "stone", .02)
    B(-16, 4.92, -.34, 16, 9.0, -.18, "asph", 0)
    for i in range(-6, 7):
        B(i * 2.4 - .6, 6.9, -.182, i * 2.4 + .6, 7.02, -.176, "cream", 0)
    B(-16, 9.0, -.2, 16, 9.16, -.03, "stone", .02)
    B(-16, 9.16, -.16, 16, 11, -.04, "slab", 0)
    r = np.random.default_rng(5)
    for x0, x1, h, k in ((-16, -8.2, 8.5, "brickB"), (-8.2, -2.6, 7.2, "brickA"), (-2.6, 3.4, 9.5, "brickB"), (3.4, 9.0, 7.0, "brickA"), (9.0, 16, 9, "brickB")):
        B(x0, 11, -.05, x1, 11.5, h, k, 0)
        B(x0, 10.86, h - .25, x1, 11.1, h, "stone", .02)
        B(x0, 10.90, 2.75, x1, 11.1, 2.95, "stone", .02)
        n = int((x1 - x0) / 1.25)
        for i in range(n):
            for j in range(3):
                x, z = x0 + (i + .5) * (x1 - x0) / n, 3.55 + j * 1.75
                q = r.uniform()
                if z + 1.2 > h:
                    continue
                B(x - .36, 10.97, z, x + .36, 11.02, z + 1.15, "w1" if q < .30 else "w2" if q < .38 else "w0", 0)
                B(x - .42, 10.90, z - .10, x + .42, 11.02, z - .02, "stone", .01)
                B(x - .02, 10.95, z, x + .02, 10.98, z + 1.15, "dark", 0)
                B(x - .36, 10.95, z + .56, x + .36, 10.98, z + .60, "dark", 0)
        x = x0 + .5
        while x + 1.5 < x1:                                                       # shut shops, one still lit
            lit = False
            B(x, 10.95, .35, x + 1.4, 11.02, 2.35, "w1" if lit else "w0", 0)
            B(x - .05, 10.90, .25, x + 1.45, 11.0, .35, "stone", .01)
            B(x + .68, 10.93, .35, x + .72, 10.96, 2.35, "dark", 0)
            x += 1.75
    # the hotel: its sign hangs over the pavement, seen between the two heads
    B(.90, 10.3, 1.42, 1.50, 10.52, 3.56, "dark", .02)
    for i, q in enumerate("HOTEL"):
        p.words(q, .33, (1.20, 10.27, 3.19 - i * .39), "neon", FACE, .03)
    p.T([(.94, 10.27, 1.46), (1.46, 10.27, 1.46), (1.46, 10.27, 3.52), (.94, 10.27, 3.52)], .016, "neon", True, res=5)
    for z in (1.7, 3.2):
        B(1.16, 10.5, z, 1.24, 11, z + .06, "frame", 0)
    # street lamp, hydrant, a bin
    p.cyl((-2.05, 9.5, 2.3), .055, 4.7, "frame", r2=.04)
    p.T([(-2.05, 9.5, 4.6), (-2.0, 9.2, 4.85), (-1.8, 8.7, 4.92)], .035, "frame", res=6)
    B(-1.95, 8.30, 4.84, -1.65, 8.8, 4.92, "frame", .02)
    B(-1.91, 8.36, 4.825, -1.69, 8.74, 4.845, "tube", 0)
    p.cyl((-1.2, 4.35, .30), .10, .66, "sauce", r2=.085)
    p.ball((-1.2, 4.35, .64), .10, "sauce")
    p.cyl((-1.2, 4.35, .42), .045, .34, "sauce", (0, math.pi / 2, 0))
    # ── light: 0 street, 1 room, 2 neon, 3 the lamp over the table
    p.group = 0
    p.spot((-1.8, 8.55, 4.75), (-1.6, 7.2, 0), 420, (1, .74, .46), 100, .12, .7)
    p.area((3, 4.0, 7.5), (0, 8.5, 0), 5.0, 260, (.38, .52, .95))
    p.point((-4.3, 10.4, 1.6), 40, (1, .70, .38), .3)
    p.area((-2.44, 3.3, 2.6), (-2.44, 3.0, 0), .8, 14, (.45, .60, 1.0))
    p.group = 1
    for x in (-2.4, 3.0):
        p.area((x, .65, TOP - .07), (x, .9, 0), 1.1, 26, (1, .90, .74), sy=.16)
    p.area((0, -2.6, 2.3), (0, 1.8, .9), 2.6, 17, (.60, .74, .92))
    p.group = 2
    for z in (1.5, 2.5, 3.5):
        p.point((1.2, 9.7, z), 95, (1, .05, .06), .25)
    p.point((2.98, WALL - .35, 2.46), 9, (1, .06, .07), .2)
    p.point((-1.4, WALL - .30, 2.60), 5, (1, .10, .12), .2)
    p.point((-3.36, 1.75, .9), 5, (.35, .85, 1), .15)
    p.group = 3
    p.spot((0, 1.55, 1.86), (0, 1.50, 0), 62, (1, .80, .55), 118, .06, .6)
    p.point((0, 1.45, 1.70), 5, (1, .80, .55), .08)
    front(p)
    chapel(p)
    p.dark((.20, .28, .50), .08)
    return p


BACK = (math.pi / 2, 0, math.pi)                                                  # writing that is read from the street


def front(p):
    """The diner from outside: brick, a tall white sign board with a red neon name, lines of light round the window."""
    B, y0, y1 = p.B, WALL + .16, WALL + .24
    a, b, z0, z1 = WIN
    d0, d1, dh = DOOR
    for x0, x1, lo, hi in ((X0 - 3, d0 - .06, 0, TOP), (d0 - .06, d1 + .06, dh + .06, TOP), (d1 + .06, a - .05, 0, TOP), (a - .05, b + .05, 0, z0 - .05), (a - .05, b + .05, z1 + .05, TOP), (b + .05, X1 + 3, 0, TOP)):
        B(x0, y0, lo - .04, x1, y1, hi, "brickA", 0)
        if lo == 0:
            B(x0, y1, -.04, x1, y1 + .03, .55, "red", .006)
            B(x0, y1, .55, x1, y1 + .045, .59, "steel", .006)
    B(X0 - 3, WALL, TOP, X1 + 3, y1 + .06, TOP + 1.7, "dark", .01)
    B(X0 - 3, y1, TOP - .10, X1 + 3, y1 + .16, TOP + .02, "steel", .02)
    B(X0 - 3, y1 + .05, TOP + 1.62, X1 + 3, y1 + .16, TOP + 1.74, "steel", .02)
    p.words("DINER", .95, (-.75, y1 + .10, TOP + .42), "neon", BACK, .05, sp=1.12)
    p.words("OPEN", .20, (.72, WALL + .10, 2.08), "neon2", BACK, .012, sp=1.1)
    for i, (z, k) in enumerate(((TOP + .14, "neon2"), (TOP + 1.50, "neon"))):
        p.T([(X0 - 2.9, y1 + .10, z), (X1 + 2.9, y1 + .10, z)], .014, k, res=5)
    for q in (d0 - .10, d1 + .10):
        p.T([(q, y1 + .03, .1), (q, y1 + .03, dh + .1)], .010, "neon", res=5)
    p.group = 2
    for x in (-2.2, -.75, .7):
        p.point((x, y1 + .75, TOP + .55), 26, (1, .07, .08), .2)
    p.point((-.7, y1 + .8, 2.4), 12, (.35, .75, 1), .3)
    p.group = 3
    p.area((.1, WALL + .5, 2.0), (.1, 5.6, 0), 1.6, 34, (1, .76, .48))
    p.area((-2.44, WALL + .4, 1.7), (-2.44, 5.0, 0), .8, 20, (1, .80, .55))


CX = 30.0                                                                          # the confessional stands far from the street


def chapel(p):
    """A confessional: two narrow stalls, a wall with a lattice between them and a hatch just above the shelf. Neither man sees the other."""
    m, B, O = p.mat, p.B, CX
    m("oak", (.045, .062, .072), .42, bump=((26, .35, .006), (90, .2, .002)), col2=(.026, .036, .044), vscale=1.6)
    m("oak2", (.075, .098, .112), .36, bump=((30, .3, .004),), col2=(.05, .068, .08), vscale=1.6)
    m("velvet", (.30, .016, .026), .85, bump=((50, .3, .004),), col2=(.2, .01, .018), vscale=1.4)
    m("flame", (1, 1, 1), emit=(1, .72, .36), strength=9)
    B(O - 5, -4, -.1, O + 5, 3.4, 0, "slab", 0)
    B(O - 5, 3.2, 0, O + 5, 3.4, 6, "stone", 0)
    F, K, Z = .92, 1.98, 2.16
    B(O - 1.30, K, 0, O + 1.30, K + .06, Z, "oak", 0)
    B(O - 1.32, F, 0, O + 1.32, K + .06, .06, "oak2", .01)
    for i in range(-5, 6):                                                         # panels of the back
        if i:
            x = O + i * .24 - (.12 if i > 0 else -.12)
            B(x - .095, K - .015, 1.02, x + .095, K, 1.96, "oak2", .012)
            B(x - .095, K - .015, .52, x + .095, K, .94, "oak2", .012)
    for q in (-1, 1):
        u, v = sorted((O + q * 1.24, O + q * 1.32))
        B(u, F, 0, v, K, Z, "oak2", .01)
        u, v = sorted((O + q * .40, O + q * 1.24))
        B(u, 1.06, .06, v, K, .42, "oak", .01)
        B(u, 1.04, .42, v, K, SEAT, "velvet", .035)
        for i in range(5):                                                         # the curtain, drawn aside
            p.cyl((O + q * (1.20 - i * .038), F + .03 + .018 * (i % 2), 1.10), .026, 1.98, "velvet", seg=12)
        u, v = sorted((O + q * .03, O + q * .29))
        B(u, 1.0, TABLE - .035, v, 1.86, TABLE, "oak2", .008)
        p.cyl((O + q * .62, 1.42, 2.09), .075, .05, "steel", r2=.05)
        p.ball((O + q * .62, 1.42, 2.055), .034, "flame")
    # the wall between: solid, a hatch, a lattice, solid
    B(O - .03, .96, 0, O + .03, K, TABLE, "oak2", .008)
    B(O - .03, .96, 1.03, O + .03, K, 1.09, "oak2", .008)
    B(O - .03, .96, 1.52, O + .03, K, Z, "oak2", .008)
    B(O - .03, 1.86, TABLE, O + .03, K, 1.52, "oak2", .008)
    for i in range(16):
        a = .98 + i * .058
        p.T([(O, a, 1.09), (O, min(a + .43, 1.86), min(1.52, 1.09 + (1.86 - a)))], .007, "oak2", res=4)
        p.T([(O, a, 1.52), (O, min(a + .43, 1.86), max(1.09, 1.52 - (1.86 - a)))], .007, "oak2", res=4)
    B(O - 1.42, F - .08, Z, O + 1.42, K + .08, Z + .10, "oak2", .02)
    B(O - 1.30, F - .03, Z + .10, O + 1.30, K + .05, Z + .30, "oak", .01)
    B(O - 1.46, F - .11, Z + .30, O + 1.46, K + .1, Z + .37, "oak2", .02)
    B(O - .022, F - .05, Z + .40, O + .022, F, Z + .80, "steel", .006)
    B(O - .12, F - .05, Z + .62, O + .12, F, Z + .664, "steel", .006)
    for q in (-1, 1):                                                              # candles on tall stands
        for j in range(3):
            x, z = O + q * (1.62 + j * .16), 1.15 + .12 * (j % 2)
            p.cyl((x, 1.3, z / 2), .012, z, "steel")
            p.cyl((x, 1.3, z + .08), .022, .16, "cream")
            p.ball((x, 1.3, z + .185), .014, "flame")
    p.group = 1
    p.spot((O + .60, 1.30, 2.03), (O + .42, 1.32, .7), 34, (1, .84, .62), 105, .05, .7)
    p.spot((O - .60, 1.30, 2.03), (O - .42, 1.32, .7), 20, (.62, .78, 1), 105, .05, .7)
    p.point((O + .55, 1.10, 1.7), 1.6, (1, .84, .62), .1)
    p.point((O - .55, 1.10, 1.7), 1.2, (.6, .76, 1), .1)
    p.area((O, -2.4, 2.6), (O, 1.5, 1.0), 2.0, 14, (.55, .70, 1))
    for q in (-1, 1):
        p.point((O + q * 1.78, 1.2, 1.55), 4, (1, .66, .34), .08)
