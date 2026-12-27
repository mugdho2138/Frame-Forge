"""Background people: one base on Sable's skeleton, so every library move works on them.

person(seed) or Person(kind="woman", hat="cap", ...). .svg(J) draws joints from bones.solve() or motion.Move.joints().
They are plainer than Sable on purpose: clothes, muted colours, small eyes, never a red scarf.
    python3 -m stickman.sable.people OUTDIR
"""
import random, sys
from dataclasses import dataclass, replace
from math import sin, cos, radians, atan2, degrees
import numpy as np, cv2
from stickman.sable import sable, face
from stickman.sable.sable import INK, UNITS, LINE, limb, solid, stroke, _d, _yaw
from stickman.sable.bones import Pose, solve

# height, shoulder half width, waist half width, limb thickness, head radius, stoop (degrees)
KINDS = {"man": (1.00, 27, 19, 1.0, 37, 0), "woman": (.94, 22, 16, .86, 36, 0), "heavy man": (.99, 34, 38, 1.3, 38, 0),
         "thin man": (1.04, 22, 14, .76, 35, 0), "old man": (.93, 24, 20, .9, 36, 18), "old woman": (.87, 23, 21, .9, 36, 18),
         "boy": (.68, 19, 15, .82, 37, 0), "girl": (.66, 18, 13, .76, 37, 0)}
SKIN = ["#eed5ba", "#d8ae8a", "#b0805f", "#875c43"]
TOPS = ["#7d8a99", "#8b9a7a", "#a8876b", "#6f7f8f", "#9a8fa6", "#b7ab8c", "#5f6b66", "#a47c74"]
LOWS = ["#4d5663", "#5d544b", "#3f4a47", "#6b6660", "#47485a"]
HAIR = ["#2b2426", "#4a352a", "#77553a", "#2f2f38"]; GREY = "#b9b7b4"


@dataclass
class Person:
    kind: str = "man"
    skin: str = SKIN[0]
    top: str = TOPS[0]
    low: str = LOWS[0]
    hair: str = HAIR[0]
    style: str = "short"        # short, crop, bald, long, bun, pony, curly
    wear: str = "shirt"         # shirt, tee, jacket, hoodie, dress, skirt
    hat: str = ""               # "", cap, beanie, sunhat, headscarf
    extra: str = ""             # "", glasses, beard, moustache, backpack, bag, stick
    face: str = ""              # empty: plain dot eyes; or any name from face.py, for a reaction

    def svg(self, J=None, view=34, scale=1.0):
        H, sw, ww, th, hr, stoop = KINDS[self.kind]
        if J is None:
            J, _ = solve(Pose(view=view, lean=(2 + stoop * .6, 0), slump=stoop, head=(0, 4 + stoop * .3, 0)))
        R = _yaw(J, view)
        p = lambda n: np.array((R[n][0], -R[n][1])) * UNITS * H
        hips, mid, neck, head = (p(n) for n in ("hips", "mid", "neck", "head"))
        narrow = .72 + .28 * abs(cos(radians(view))); sw, ww = sw * narrow, ww * narrow
        side = 1 if view >= 0 else -1
        unit = lambda v: v / max(np.linalg.norm(v), 1e-6)
        up = unit(neck - mid); acr = np.array((-up[1], up[0]))
        if acr[0] < 0: acr = -acr
        far, near = sorted("lr", key=lambda s: R[s + "sh"][2])

        def arm(s):
            a, e, w = p(s + "sh"), p(s + "el"), p(s + "wr"); a = a * .75 + neck * .25 + unit(hips - neck) * 8
            t = 9.5 * th; sleeve_end = e + (w - e) * .82 if self.wear != "tee" else a + (e - a) * .62
            pts = [a, e, sleeve_end] if self.wear != "tee" else [a, sleeve_end]
            sleeve = solid(limb(pts, [(0, t * 1.15), (.5, t * .85), (1, t * .78)], True, .2), self.top)
            bare = solid(limb([sleeve_end if self.wear != "tee" else a + (e - a) * .55, e, w] if self.wear == "tee" else [sleeve_end, w],
                              [(0, t * .62), (1, t * .5)], True, .3), self.skin)
            d = unit(w - e); c = w + d * 9 * th
            hand = solid(limb([w - d * 2, c + d * 5 * th], [(0, 5.5 * th), (.6, 9.5 * th), (1, 7 * th)], True, .9), self.skin)
            return dict(line=bare[0] + hand[0] + sleeve[0], col=bare[1] + hand[1] + sleeve[1], a=a, e=e)

        def leg(s):
            a, k, f = p(s + "hip"), p(s + "knee"), p(s + "ankle"); t = 11.5 * th
            a = a + unit(hips - neck) * 2 + acr * (-1 if s == "l" else 1) * ww * .25 * abs(cos(radians(view)))
            bare = self.wear in ("dress", "skirt")
            tube = solid(limb([a, k, f], [(0, t * (.8 if bare else 1.15)), (.5, t * .72 if bare else t * .9), (1, t * .52 if bare else t * .78)], True, .2),
                         self.skin if bare else self.low)
            toe = np.array((side * (8 + 20 * abs(sin(radians(view)))), 6.0))
            shoe = solid(limb([f + (-side * 4, 2), f + toe], [(0, 9 * th + 1), (1, 7 * th + 1)], True, 1.1), "#38333a")
            return tube[0] + shoe[0], tube[1] + shoe[1]

        def torso():
            sh = neck - up * 15
            def at(c, w): return (c - acr * w, c + acr * w)
            (a0, a1), (m0, m1), (h0, h1) = at(sh, sw), at(mid, (sw + ww) * .46 if self.kind != "heavy man" else ww * 1.06), at(hips + up * 8, ww)
            n0, n1 = neck - acr * 9, neck + acr * 9
            f = lambda v: f"{v[0]:.1f} {v[1]:.1f}"
            d = f"M{f(n0)}Q{f(a0 + up * 14)} {f(a0)}Q{f(m0)} {f(h0)}Q{f(hips - up * 3)} {f(h1)}Q{f(m1)} {f(a1)}Q{f(a1 + up * 14)} {f(n1)}Z"
            pants = f"M{f(h0 + up * 14)}L{f(h1 + up * 14)}L{f(h1)}Q{f(hips - up * 7)} {f(h0)}Z"
            line, col = solid(d, self.top)
            if self.wear not in ("dress", "skirt", "hoodie"):
                col += f'<path d="{pants}" fill="{self.low}"/>' + stroke(f"M{f(h0 + up * 14)}L{f(h1 + up * 14)}", 4)
            sk = ""
            if self.wear in ("dress", "skirt"):
                lk, rk = p("lknee"), p("rknee"); hem = max(lk[1], rk[1]) - (14 if self.wear == "skirt" else 0)
                left, right = min(lk[0], rk[0], h0[0]) - 13, max(lk[0], rk[0], h1[0]) + 13
                w0 = hips + up * 30; q = f"M{f(w0 - acr * ww)}L{f(w0 + acr * ww)}Q{right:.1f} {(w0[1] + hem) / 2:.1f} {right:.1f} {hem:.1f}" \
                    f"Q{(left + right) / 2:.1f} {hem + 14:.1f} {left:.1f} {hem:.1f}Q{left:.1f} {(w0[1] + hem) / 2:.1f} {f(w0 - acr * ww)}Z"
                sk = "".join(solid(q, self.top if self.wear == "dress" else self.low))
            det = ""
            if self.wear == "jacket":
                det = stroke(f"M{f(neck - up * 8)}L{f(hips + up * 22)}", 4) + stroke(f"M{f(n0 - up * 2)}L{f(neck - up * 34)}L{f(n1 - up * 2)}", 4)
            elif self.wear == "shirt":
                det = stroke(f"M{f(n0 - up * 3)}L{f(neck - up * 20)}L{f(n1 - up * 3)}", 4)
            elif self.wear == "hoodie":
                det = stroke(f"M{f(n0)}Q{f(neck - up * 40)} {f(n1)}", 5) + stroke(f"M{f(hips - acr * ww * .75 + up * 16)}L{f(hips - acr * ww * .45 + up * 40)}L{f(hips + acr * ww * .45 + up * 40)}L{f(hips + acr * ww * .75 + up * 16)}", 4) \
                    + "".join(stroke(f"M{f(neck + acr * k * 6 - up * 20)}L{f(neck + acr * k * 7 - up * 46)}", 3) for k in (-1, 1))
            return line, col, sk, det

        def head_svg():
            hx, hy = head; r = hr; look = view * .8
            fx = sin(radians(look)) * r * .46
            roll = degrees(atan2((head - neck)[0], -(head - neck)[1])) * .6
            behind, front = "", ""
            h = self.hair
            if self.style == "long":
                behind = "".join(solid(f"M{-r*.95} {-r*.3}C{-r*1.45} {r*.7} {-r*1.25} {r*1.45} {-r*.7} {r*1.6}L{r*.7} {r*1.6}C{r*1.25} {r*1.45} {r*1.45} {r*.7} {r*.95} {-r*.3}Z", h))
            if self.style == "pony":
                behind = "".join(solid(f"M{-side*r*.6} {-r*.6}C{-side*r*1.9} {-r*.7} {-side*r*1.7} {r*.9} {-side*r*1.15} {r*1.2}C{-side*r*1.2} {r*.4} {-side*r*1.0} {0} {-side*r*.6} {-r*.1}Z", h))
            if self.style == "bun":
                behind = f'<circle cx="{-side*r*.55}" cy="{-r*.98}" r="{r*.42}" fill="{h}" stroke="{INK}" stroke-width="{LINE}"/>'
            cap = f"M{-r*1.02} {-r*.05}C{-r*1.12} {-r*1.45} {r*1.12} {-r*1.45} {r*1.02} {-r*.05}"
            if self.style in ("short", "long", "bun", "pony"):
                front = sable.part(cap + f"C{r*.6} {-r*.75} {-r*.3+fx} {-r*.35} {-r*1.02} {-r*.05}Z", h, 5)
            elif self.style == "crop":
                front = sable.part(cap + f"C{r*.55} {-r*.62} {-r*.55} {-r*.62} {-r*1.02} {-r*.05}Z", h, 5)
            elif self.style == "curly":
                front = "".join(solid(" ".join(f"M{x*r-r*.34} {y*r}a{r*.34} {r*.34} 0 1 0 {r*.68} 0a{r*.34} {r*.34} 0 1 0 {-r*.68} 0" for x, y in
                        ((-.85, -.35), (-.6, -.82), (0, -1.0), (.6, -.82), (.85, -.35))), h))
            elif self.style == "bald":
                front = stroke(f"M{-r*.55} {-r*.62}q{r*.2} {-r*.2} {r*.45} {-r*.22}", 3)
            hat = ""
            if self.hat == "cap":
                hat = sable.part(f"M{-r*1.04} {-r*.42}C{-r*1.0} {-r*1.5} {r*1.0} {-r*1.5} {r*1.04} {-r*.42}Z", self.low, 5) + \
                      sable.part(f"M{side*r*.2} {-r*.45}Q{side*r*1.3} {-r*.62} {side*r*1.65} {-r*.32}Q{side*r*1.1} {-r*.3} {side*r*.2} {-r*.34}Z", self.low, 5)
            elif self.hat == "beanie":
                hat = sable.part(f"M{-r*1.05} {-r*.4}C{-r*1.05} {-r*1.75} {r*1.05} {-r*1.75} {r*1.05} {-r*.4}Z", self.top, 5) + stroke(f"M{-r*1.0} {-r*.55}Q0 {-r*.8} {r*1.0} {-r*.55}", 4)
            elif self.hat == "sunhat":
                hat = sable.part(f"M{-r*.8} {-r*.62}C{-r*.8} {-r*1.62} {r*.8} {-r*1.62} {r*.8} {-r*.62}Z", "#cbb98e", 5) + \
                      sable.part(f"M{-r*1.6} {-r*.52}Q0 {-r*.95} {r*1.6} {-r*.52}Q0 {-r*.42} {-r*1.6} {-r*.52}Z", "#cbb98e", 5)
            elif self.hat == "headscarf":
                behind = "".join(solid(f"M0 {-r*1.18}C{-r*1.6} {-r*1.15} {-r*1.3} {r*.5} {-r*.95} {r*1.05}Q{-r*.6} {r*1.6} 0 {r*1.72}Q{r*.6} {r*1.6} {r*.95} {r*1.05}C{r*1.3} {r*.5} {r*1.6} {-r*1.15} 0 {-r*1.18}Z", self.low))
                front = sable.part(cap + f"C{r*.7} {-r*.8} {-r*.7} {-r*.8} {-r*1.02} {-r*.05}Z", self.low, 5)
            if self.face:
                eyes = f'<g transform="translate({fx:.1f} 2) scale({.86*(1-abs(look)/260):.3f} .86)">{face.eyes(self.face, 0, 2)}</g>'
            else:
                female = self.kind in ("woman", "old woman", "girl")
                eyes = "".join(f'<ellipse cx="{fx + k * 11:.1f}" cy="0" rx="4.2" ry="5.4" fill="{INK}"/>' +
                               (stroke(f"M{fx + k * 14:.1f} -4l{k * 5} -3", 2.8) if female else stroke(f"M{fx + k * 5:.1f} -12q{k * 6} -3 {k * 12} 0", 3.2)) for k in (-1, 1))
            ex = ""
            if self.extra == "glasses":
                ex = f'<g transform="translate({fx:.1f} 2)">' + "".join(f'<circle cx="{x}" cy="0" r="9.5" fill="none" stroke="{INK}" stroke-width="3.2"/>' for x in (-13, 13)) + stroke("M-4 -1q4 -4 8 0", 3) + "</g>"
            if self.extra == "beard":
                ex = sable.part(f"M{-r*.8+fx*.4} {r*.3}C{-r*.4+fx} {r*.62} {r*.4+fx} {r*.62} {r*.8+fx*.4} {r*.3}C{r*.82+fx*.4} {r*1.05} {r*.3+fx*.6} {r*1.42} {fx*.6} {r*1.42}C{-r*.3+fx*.6} {r*1.42} {-r*.82+fx*.4} {r*1.05} {-r*.8+fx*.4} {r*.3}Z", h, 4.4) \
                     + stroke(f"M{fx-7} {r*.74}q7 4 14 0", 3, "#e9e4da")
            if self.extra == "moustache":
                ex = sable.part(f"M{fx-17} {r*.62}Q{fx-7} {r*.32} {fx} {r*.46}Q{fx+7} {r*.32} {fx+17} {r*.62}Q{fx+6} {r*.64} {fx} {r*.56}Q{fx-6} {r*.64} {fx-17} {r*.62}Z", h, 3)
            circle = f'<circle r="{r}" fill="{self.skin}" stroke="{INK}" stroke-width="{LINE}"/>'
            return f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({roll:.1f})">{behind}{circle}{eyes}{front}{ex}{hat}</g>'

        arms = {s: arm(s) for s in "lr"}; legs = {s: leg(s) for s in "lr"}
        tl, tc, skirt, det = torso()
        fl, nl = sorted("lr", key=lambda s: R[s + "knee"][2] + R[s + "ankle"][2])
        nk = solid(limb([neck + up * 4, neck + (head - neck) * .7], [(0, 7.5), (1, 7)], True, .2), self.skin)
        back = ""
        if self.extra == "backpack":
            c = mid + up * 18 - acr * side * (sw * .9 + 17)
            back = "".join(solid(limb([c + up * 34, c - up * 30], [(0, 17), (.5, 22), (1, 19)], True, 1.0), "#6d5f4e"))
        out = [back, arms[far]["line"], arms[far]["col"], legs[fl][0], legs[fl][1], nk[0], legs[nl][0], arms[near]["line"], tl, nk[1], tc, legs[nl][1]]
        if self.wear in ("dress", "skirt"): out.append(skirt)
        else: out.append(tc)
        out.append(det)
        a, e = arms[near]["a"], arms[near]["e"]; d = unit(e - a); n = np.array((-d[1], d[0])); c = a + (e - a) * .42
        cid = f"arm{self.kind[0]}{int(abs(c[0]) * 97 + abs(c[1]) * 13 + abs(sw) * 7)}"
        cut = [c + n * 700, c + n * 700 + d * 700, c - n * 700 + d * 700, c - n * 700]
        out += [f'<defs><clipPath id="{cid}"><path d="{_d(np.array(cut))}"/></clipPath></defs>', f'<g clip-path="url(#{cid})">{arms[near]["line"]}</g>', arms[near]["col"]]
        if self.extra == "bag":
            w = p(near + "wr") + (0, 20)
            out.append(stroke(f"M{w[0]-12:.0f} {w[1]+10:.0f}Q{w[0]:.0f} {w[1]-18:.0f} {w[0]+12:.0f} {w[1]+10:.0f}", 6) +
                       sable.part(f"M{w[0]-24:.0f} {w[1]+8:.0f}h48l5 42h-58Z", "#8a6e52", 6))
        if self.extra == "stick":
            w = p(near + "wr") + (side * 4, 10)
            out.insert(len(out) - 2, stroke(f"M{w[0]:.0f} {w[1]-8:.0f}L{w[0]+side*16:.0f} {-6}", 15) + stroke(f"M{w[0]:.0f} {w[1]-8:.0f}L{w[0]+side*16:.0f} {-6}", 6, "#8a6a48"))
        out.append(head_svg())
        body = "".join(out)
        W, Hh, BASE = sable.W, sable.H, sable.BASE
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="{-W/2} {-BASE} {W} {Hh}">{body}</svg>'


def person(seed, kind=None):
    """A random but believable extra. The same seed always gives the same person."""
    r = random.Random(seed); kind = kind or r.choice(list(KINDS))
    female = kind in ("woman", "old woman", "girl"); old = kind.startswith("old")
    hat = r.choice(["", "", "", "cap", "beanie", "sunhat"] + (["headscarf"] if female else []))
    style = r.choice(["long", "bun", "pony"] if female else ["short", "crop", "curly"] + (["bald", "bald"] if old or kind == "heavy man" else []))
    if kind == "old woman": style = "bun"
    wear = r.choice(["dress", "skirt", "shirt", "jacket", "hoodie"] if female else ["shirt", "tee", "jacket", "hoodie"])
    extra = r.choice(["", "", "", "glasses", "backpack", "bag"] + ([] if female or kind == "boy" else ["beard", "moustache"]))
    if old: extra = r.choice(["stick", "stick", "glasses"]); wear = "dress" if female else r.choice(["shirt", "jacket"])
    if kind == "old woman": hat = r.choice(["", "", "headscarf"])
    if hat in ("cap", "beanie", "sunhat") and style in ("curly", "bun"): style = "long" if female else "short"      # a hat sits on flat hair
    return Person(kind, r.choice(SKIN), r.choice(TOPS), r.choice(LOWS), GREY if old else r.choice(HAIR), style, wear, hat, extra)


# ── sheets ──
def tile(svg, name, W=260, H=380, k=.56, floor=34):
    im = sable.raster(svg, int(sable.W * k)); bg = np.full((H, W, 3), (232, 236, 237), np.uint8)
    y = H - floor
    cv2.line(bg, (10, y + 4), (W - 10, y + 4), (150, 150, 156), 2, cv2.LINE_AA)
    h, w = im.shape[:2]; M = np.float32([[1, 0, W / 2 - w / 2], [0, 1, y - sable.BASE * k]])
    im = cv2.warpAffine(im, M, (W, H)); a = im[..., 3:4]
    bg = (bg * (1 - a) + im[..., 2::-1] * 255 * a + .5).astype(np.uint8)
    cv2.putText(bg, name, (10, H - 10), cv2.FONT_HERSHEY_DUPLEX, .55, (40, 38, 42), 1, cv2.LINE_AA)
    return bg


def grid(tiles, cols):
    tiles = tiles + [np.full_like(tiles[0], 236)] * (-len(tiles) % cols)
    return np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])


def sheets(out):
    base = [Person("man", SKIN[1], TOPS[0], LOWS[0], HAIR[0], "short", "shirt"),
            Person("woman", SKIN[0], TOPS[7], LOWS[2], HAIR[1], "long", "dress"),
            Person("heavy man", SKIN[2], TOPS[1], LOWS[1], HAIR[0], "bald", "tee", extra="moustache"),
            Person("thin man", SKIN[0], TOPS[3], LOWS[4], HAIR[2], "crop", "hoodie"),
            Person("old man", SKIN[1], TOPS[5], LOWS[1], GREY, "bald", "jacket", extra="stick"),
            Person("old woman", SKIN[2], TOPS[4], LOWS[3], GREY, "bun", "dress", extra="stick"),
            Person("boy", SKIN[0], TOPS[6], LOWS[0], HAIR[0], "curly", "tee"),
            Person("girl", SKIN[1], TOPS[2], LOWS[2], HAIR[0], "pony", "dress")]
    sable_ref = sable.svg(Pose(view=34, face="calm"))
    cv2.imwrite(f"{out}/Sable people 1 base bodies.png", grid([tile(sable_ref, "Sable (for size)")] + [tile(q.svg(), q.kind) for q in base] + [], 5))
    m = base[0]; w = base[1]
    var = [(replace(m, wear=x), x) for x in ("shirt", "tee", "jacket", "hoodie")] + [(replace(w, wear=x), x) for x in ("dress", "skirt")] + \
          [(replace(m, hat=x), x) for x in ("cap", "beanie", "sunhat")] + [(replace(w, hat="headscarf", wear="dress"), "headscarf")] + \
          [(replace(m, style=x), x + " hair") for x in ("short", "crop", "curly", "bald")] + [(replace(w, style=x), x + " hair") for x in ("long", "bun", "pony")] + \
          [(replace(m, extra=x), x) for x in ("glasses", "beard", "moustache", "backpack", "bag")]
    cv2.imwrite(f"{out}/Sable people 2 clothes hair hats.png", grid([tile(q.svg(), n) for q, n in var], 6))
    cv2.imwrite(f"{out}/Sable people 3 random crowd.png", grid([tile(person(i).svg(view=v), f"seed {i}") for i, v in zip(range(3, 19), [34, -34, 0, 55] * 4)], 8))


def moves(out):
    from stickman.sable import motion
    who = [person(5, "man"), person(8, "woman"), person(2, "heavy man"), person(11, "boy")]
    rows = []
    for q, n in zip(who, ("walk", "run", "walk", "scared walk")):
        m = motion.Move(n)
        rows.append(np.hstack([tile(q.svg(m.joints(t), view=68), f"{q.kind}: {n}") for t in np.linspace(0, m.seconds, 7)[:-1]]))
    cv2.imwrite(f"{out}/moves.png", np.vstack(rows))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/people"
    import os; os.makedirs(out, exist_ok=True)
    sheets(out)
    if "--moves" in sys.argv: moves(out)
