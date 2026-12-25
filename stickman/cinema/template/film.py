"""How the places, things and people of this film look. What happens, when, and from where we see it stands in plan.json.
Metres, y up, +z towards the camera. Look up the real size and shape of a thing before you build it."""
from stickman.cinema.kit import *

M = Movie(__file__, globals())

M.cast(
    rafi=Who(Look(name="rafi", skin="c68a5c", hair="241b1a", low="none", scarf="", belly=.94), top="3f6f8f", legs="4a4f5c", feet="shoe", hair="sajib", neck="shirt", sleeve="half"),
    omar=Who(Look(name="omar", skin="d79c6c", hair="2a1c18", low="none", scarf="", belly=.92, style="curly"), top="b5533c", legs="35425f", feet="shoe", neck="knit"),
)


@M.set("room", inside=True)
def room(s, hour):
    s.box((0, -.05, 3), (9, .1, 10), hexc("c9a27a"), WOOD)                                              # floor and its boards
    for x in np.arange(-4.2, 4.3, .33): s.box((x, .002, 3), (.010, .004, 10), hexc("5d4a38"), PLAIN)
    s.box((0, 1.9, -1.45), (9, 3.9, .10), hexc("a9b3a2"), CLAY); s.box((0, .07, -1.38), (9, .14, .03), hexc("e4ddcc"), PLAIN)
    s.box((.95, 1.62, -1.385), (.92, 1.12, .05), hexc("efe9da"), WOOD); s.box((.95, 1.62, -1.355), (.78, .98, .02), (1.5, 1.6, 1.7) if 7 < hour < 17 else (1.7, .9, .4) if 5.5 < hour < 19 else (.03, .05, .10), GLOW, tr=1.0)    # a window with light behind it
    s.box((.95, 1.62, -1.34), (.03, .98, .03), hexc("efe9da"), WOOD); s.box((.95, 1.62, -1.34), (.78, .03, .03), hexc("efe9da"), WOOD)
    s.box((-.85, 1.72, -1.30), (.95, .035, .22), hexc("b08050"), WOOD)                                    # a shelf with books and a jar
    for i, (h, c) in enumerate(((.24, "7a3b30"), (.21, "2f4f6b"), (.26, "b59a5a"), (.20, "566a4a"), (.23, "8a4a44"))): s.box((-1.20 + i * .055, 1.738 + h / 2, -1.30), (.045, h, .16), hexc(c), PLAIN)
    s.tube([(-.60, 1.74, -1.30), (-.60, 1.90, -1.30)], .055, hexc("9ab0a8"), PLAIN, 20, cap=True)
    s.box((.20, .715, -.32), (1.05, .045, .56), hexc("c08a58"), WOOD)                                     # the table: its top is at .7375
    for x in (-.27, .67):
        for z in (-.54, -.10): s.box((x, .345, z), (.055, .69, .055), hexc("a07048"), WOOD)


@M.thing("cup")
def cup(s):
    y = np.linspace(-.05, .05, 8); a = np.linspace(0, 2 * np.pi, 33)[:-1]; r = .034 + .008 * (y + .05) / .10
    s.grid(np.stack(np.broadcast_arrays(r[:, None] * np.cos(a), y[:, None], r[:, None] * np.sin(a)), -1), np.zeros((8, 32, 2)), hexc("e9e2d2"), PLAIN, tr=.5, wrap=True, flip=True)
    s.tube([(0, .048, 0), (0, .050, 0)], .042, hexc("d8cfba"), PLAIN, 32, cap=True)


@M.thing("coin")
def coin(s): s.tube([(0, -.004, 0), (0, .004, 0)], .024, hexc("e8b83c"), PLAIN, 28, cap=True, tr=.75)


M.ready()
