"""Sable's face: everything he feels is in the eyes and brows. The mouth exists only while he speaks.

An eye is drawn for the RIGHT side of the picture; +x is outward (away from the nose), +y is down. The left eye is its mirror.
Units are drawing units (303 to a metre); the head's radius is 40.
"""
INK = "#17151a"; WHITE = "#fffdf8"; WATER = "#8fc3e8"
SW = 5.2


def _p(d, fill="none", w=SW, c=INK): return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def line(x0, y0, x1, y1, w=SW): return _p(f"M{x0} {y0}L{x1} {y1}", w=w)
def arc(x0, y0, x1, y1, bow, w=SW): return _p(f"M{x0} {y0}Q{(x0+x1)/2} {(y0+y1)/2-bow*2} {x1} {y1}", w=w)


def D(wd=11, h=14, inner=0, outer=0, sag=0, pupil=0.0, y=0):
    """Lid on top, round below. inner/outer: height of the lid's ends (negative is higher). sag: lid bows down."""
    a, b = y - 5 + inner, y - 5 + outer
    s = _p(f"M{-wd} {a}Q0 {(a+b)/2+sag} {wd} {b}C{wd} {b+h*1.25} {-wd} {a+h*1.25} {-wd} {a}Z", WHITE)
    if pupil: m = (a + b) / 2 + sag * .5 + 1; s += f'<path d="M{-pupil} {m}a{pupil} {pupil*1.25} 0 0 0 {pupil*2} 0z" fill="{INK}"/>'
    return s


def O(rx=9, ry=13, pupil=0.0, y=0):
    s = f'<ellipse cx="0" cy="{y}" rx="{rx}" ry="{ry}" fill="{WHITE}" stroke="{INK}" stroke-width="{SW}"/>'
    return s + (f'<circle cx="0" cy="{y}" r="{pupil}" fill="{INK}"/>' if pupil else "")


def DOME(wd=11, h=13, inner=0, outer=0, y=0):
    """Flat below, round above."""
    a, b = y + 5 + inner, y + 5 + outer
    return _p(f"M{-wd} {a}C{-wd} {a-h*1.3} {wd} {b-h*1.3} {wd} {b}Q0 {(a+b)/2} {-wd} {a}Z", WHITE)


def brow(inner, outer, bow=0, x0=-11, x1=13, w=7.0): return arc(x0, inner, x1, outer, bow * .15, w)


def tear(x, y, s=1.0):
    return _p(f"M{x} {y-7*s}C{x+6*s} {y} {x+5*s} {y+6*s} {x} {y+6*s}C{x-5*s} {y+6*s} {x-6*s} {y} {x} {y-7*s}Z", WATER, 2.6)


def stream(x, y, ln): return _p(f"M{x-5} {y}Q{x-2} {y+ln*.5} {x-4} {y+ln}Q{x+1} {y+ln+4} {x+5} {y+ln}Q{x+7} {y+ln*.5} {x+5} {y}Z", WATER, 2.6)
def drop(x, y): return tear(x, y, 1.1)
def vein(x, y): return "".join(_p(f"M{x+a*9} {y+b*3}Q{x+a*3} {y+b*3} {x+a*3} {y+b*9}", w=3.6, c="#c9402c") for a in (-1, 1) for b in (-1, 1))
def blush(x, y): return "".join(line(x + k * 6, y - 3, x + k * 6 - 4, y + 3, 2.6) for k in (-1, 0, 1))
def shade(n=5): return "".join(line(-22 + i * 11, -38, -22 + i * 11, -22 - (i % 2) * 5, 2.6) for i in range(n))
def spiral(r=11):
    import math
    pts = [(math.cos(t) * t * r / 13, math.sin(t) * t * r / 13) for t in [i * .35 for i in range(2, 38)]]
    return _p("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), w=3.4)


# name: (eye on the right of the picture, eye on the left if it differs else None, marks on the face)
# marks are in head coordinates (0,0 is the middle of the face)
def _e(r, l=None, m=""): return (r, l, m)


E = {
    "calm": _e(line(-10, 0, 10, 0, 6) + f'<path d="M-6 1a6 7 0 0 0 12 0z" fill="{INK}"/>'),
    "normal": _e(D(11, 10, pupil=4) + brow(-14, -16)),
    "happy": _e(arc(-11, 2, 11, 0, 4, 6) + brow(-12, -15)),
    "pleased": _e(D(11, 8, 0, -2, pupil=4) + brow(-12, -15)),
    "laughing": _e(arc(-12, 3, 12, 1, 7, 6.5) + brow(-13, -18)),
    "excited": _e(D(11, 12, 0, -1, pupil=4) + brow(-16, -20)),
    "triumph": _e(arc(-11, 3, 11, 0, 5, 6.5) + brow(-8, -18)),
    "confident":   _e(D(11, 12, 1, -1, pupil=4.5) + brow(-13, -14, 1), D(11, 12, 1, -1, pupil=4.5) + brow(-17, -21, 2)),
    "proud": _e(arc(-11, 0, 11, -2, -4) + brow(-13, -17)),
    "smug":        _e(D(11, 9, 0, -2, pupil=4) + brow(-13, -12), D(11, 9, 0, -2, pupil=4) + brow(-16, -20, 3)),
    "devious":     _e(D(12, 10, 6, -4, pupil=3.5) + brow(-7, -20, -2, w=6)),
    "love": _e(D(11, 8, -1, 0, pupil=4.5) + brow(-14, -14)),
    "shy": _e(D(10, 8, pupil=4, y=4) + brow(-11, -10)),
    "embarrassed": _e(D(9, 7, pupil=3.5, y=3) + brow(-15, -10), m=drop(32, -18)),
    "surprised": _e(O(9, 11, 3.2) + brow(-19, -21)),
    "shocked":     _e(O(11.5, 16, 2.0), m=shade()),
    "curious": _e(O(8.5, 11, 4) + brow(-19, -21), D(10, 8, pupil=4) + brow(-11, -11)),
    "confused":    _e(D(11, 14, 1, -1, pupil=3.5), O(8, 13, 3.5) + brow(-20, -18, 4)),
    "incredulous": _e(D(11, 14, -2, 2, pupil=3) + line(-12, -17, 12, -13), D(7, 8, pupil=3) + line(-10, -18, 10, -21)),
    "suspicious":  _e(D(11, 7, -1, 0, pupil=4) + line(-12, -10, 12, -12, 5), D(11, 7, -1, 0, pupil=4) + line(-12, -9, 12, -11, 5)),
    "serious":     _e(D(11, 11, 1, -1, pupil=4) + line(-12, -10, 12, -14, 6)),
    "determined":  _e(D(12, 13, 6, -3, pupil=4) + line(-13, -5, 13, -18, 7)),
    "cold":        _e(D(11, 5, 1, -1, pupil=3) + line(-12, -10, 11, -11, 4)),
    "irritated":   _e(D(11, 12, 3, -2, pupil=3.5) + line(-13, -8, 11, -12)),
    "angry":       _e(D(12, 14, 8, -5, pupil=3.5) + line(-13, -4, 13, -20, 7.5)),
    "rage":        _e(_p("M-11 1L12 -10Q14 9 1 10Q-9 10 -11 1Z", WHITE) + f'<circle cx="0" cy="1" r="1.9" fill="{INK}"/>' + line(-14, -5, 14, -21, 8.5), m=vein(19, -28)),
    "disgusted":   _e(D(11, 9, 2, -1, pupil=3.5) + line(-13, -11, 11, -14), _p("M-10 -1Q-3 -6 2 -1Q7 3 10 -2", w=6) + line(-12, -12, 10, -7) + line(-7, 8, 5, 10, 3)),
    "sad":         _e(D(11, 13, -5, 4, pupil=5) + brow(-19, -9, -1)),
    "teary": _e(D(11, 10, -2, 2, pupil=4.5) + brow(-17, -11), m=drop(-22, 15)),
    "crying":      _e(arc(-11, -3, 11, 1, -6, 6) + brow(-20, -11), m=stream(-17, 8, 20) + stream(17, 8, 20)),
    "sobbing":     _e(_p("M-11 -8L8 0L-11 8", w=6) + brow(-20, -15), m=stream(-19, 9, 24) + stream(19, 9, 24)),
    "worried":     _e(D(10, 13, -4, 2, pupil=4) + brow(-20, -13, 1), m=drop(33, -16)),
    "nervous":     _e(DOME(10, 12, -2, 1) + brow(-18, -13, 2), m=drop(33, -18) + drop(31, -2)),
    "stressed":    _e(_p("M-9 -6L7 0L-9 6", w=5) + brow(-17, -13), m=shade(5) + drop(33, -12)),
    "scared":      _e(O(9.5, 13, 2.4) + brow(-22, -14, -2), m=drop(33, -18)),
    "terrified":   _e(O(11, 15.5, 1.6) + brow(-25, -16, -2), m=shade(5) + drop(33, -16) + drop(-33, -10)),
    "pain":        _e(_p("M9 -8L-8 0L9 8", w=6).replace("9 -8L-8 0L9 8", "-10 -8L8 0L-10 8") + brow(-13, -20)),
    "tired":       _e(D(11, 7, -1, 3, 0, 3.5) + line(-9, 12, 8, 13, 3) + brow(-13, -10)),
    "exhausted":   _e(D(11, 8, -2, 4, 0, 3.5) + line(-9, 13, 7, 15, 3) + line(-6, 19, 4, 20, 2.6) + brow(-16, -8, -1), m=drop(33, -14) + drop(-33, -4)),
    "sleepy":      _e(line(-11, 1, 11, 1, 6) + f'<path d="M-5 2a5 5 0 0 0 10 0z" fill="{INK}"/>'),
    "asleep":      _e(arc(-10, -1, 10, -1, -6)),
    "bored":       _e(D(11, 12, pupil=4)),
    "pensive":     _e(_p("M-11 0Q-9 6 0 6Q9 6 11 1") + line(-12, -1, 12, -1) + brow(-12, -11, 1)),
    "empty":       _e(f'<circle cx="0" cy="2" r="3.4" fill="{INK}"/>', m=shade(5)),
    "sick":        _e(_p("M-11 0Q-6 -6 0 0Q6 6 11 0", w=5.4) + brow(-17, -9, -1), m=shade(5) + drop(33, -12)),
    "dizzy":       _e(spiral(12)),
    "dead_tired":  _e(line(-7, -7, 7, 7, 5) + line(-7, 7, 7, -7, 5)),
    "blink":       _e(line(-11, 1, 11, 1, 6)),
    "wink": _e(D(11, 9, 0, -1, pupil=4) + brow(-13, -17), line(-11, 1, 11, -1, 6) + brow(-11, -12)),
}


def eyes(name, fx, fy, gap=15.5):
    r, l, marks = E[name]; l = l or r
    return (f'<g transform="translate({fx+gap} {fy})">{r}</g>' f'<g transform="translate({fx-gap} {fy}) scale(-1 1)">{l}</g>'
            f'<g transform="translate({fx} {fy})">{marks}</g>')


def mouth(kind, fx, fy):
    """Only for speech. "": closed, and then nothing is drawn. a: wide open, e: flat open, o: round, m: a small line."""
    y = fy + 24
    if not kind: return ""
    if kind == "m": return line(fx - 6, y, fx + 6, y, 4.4)
    if kind == "e": return _p(f"M{fx-10} {y-2}Q{fx} {y-4} {fx+10} {y-2}Q{fx} {y+9} {fx-10} {y-2}Z", "#5a1f1a", 3.6)
    if kind == "o": return f'<ellipse cx="{fx}" cy="{y+1}" rx="5" ry="6.5" fill="#5a1f1a" stroke="{INK}" stroke-width="3.6"/>'
    if kind == "a": return _p(f"M{fx-10} {y-3}Q{fx} {y-6} {fx+10} {y-3}Q{fx+8} {y+12} {fx} {y+12}Q{fx-8} {y+12} {fx-10} {y-3}Z", "#5a1f1a", 3.6)
    raise ValueError(kind)
