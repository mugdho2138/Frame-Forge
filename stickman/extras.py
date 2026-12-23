"""Your own drawings on a character. Put the name in a character's "extra" list to wear it.

p.k is a cairo context. On the head, (0, 0) is its middle, 0.30 its radius and up is positive. On the body, (0, 0) is the hips.
"""
from stickman import stick


@stick.extra("crown")
def crown(p, L, P):
    k, x = p.k, P.turn * 0.03  # small things slide a little as the head turns
    k.move_to(x - 0.21, 0.19)
    for i in range(5):
        k.line_to(x - 0.23 + 0.115 * i, 0.42 if i % 2 == 0 else 0.29)
    k.line_to(x + 0.21, 0.19); k.close_path()
    p.soft("f2c230", -0.2, 0.19, 0.2, 0.42); k.fill_preserve(); p.ink(0.030)
    p.oval(x, 0.245, 0.024, 0.024); k.set_source_rgb(*stick._rgb("d8352a")); k.fill_preserve(); p.ink(0.010)
