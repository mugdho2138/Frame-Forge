"""One still for each moment after the hook."""
import sys, os
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).resolve().parent)]
import hook as K
from hook import T, L, np, pi, sin, cos, Shape, mat, lin, norm, ss, replace, stick, keep, Set, NIGHT, GOLDEN, Stage, P, flame, hand, HERE
from stickman.render import NOON, Card
from stickman import lettering
from things import R
import cairocffi as cr

DAY = replace(NOON, sun=(0.45, 0.62, 0.62), sun_color=(4.2, 3.5, 2.6), sky_color=(0.80, 0.92, 1.25), fog=(0.72, 0.82, 0.93), fog_density=0.0030, sky_horizon=(0.80, 0.88, 0.95), sky_zenith=(0.22, 0.46, 0.80), cloud=0.45)
DAWN = replace(GOLDEN, sun=(0.55, 0.30, 0.55), sun_color=(4.0, 2.5, 1.35), sky_color=(0.56, 0.62, 0.92), fog=(0.86, 0.72, 0.66), fog_density=0.0034, sky_horizon=(0.98, 0.78, 0.62), sky_zenith=(0.32, 0.46, 0.74), sky_glow=(0.7, 0.36, 0.14), card_sun=(1.03, 0.96, 0.88), card_shade=(0.84, 0.80, 0.86), glow=1.0)
ROOM = replace(NIGHT, sun=(-0.25, 0.55, 0.9), sun_color=(0.5, 0.36, 0.22), sky_color=(0.62, 0.50, 0.42), bounce=(0.26, 0.18, 0.13), fog=(0.3, 0.24, 0.2), fog_density=0.0, exposure=1.15, card_sun=(0.94, 0.88, 0.82), card_shade=(0.86, 0.80, 0.78), glow=1.0, bloom=0.5, grade_lo=(0.99, 0.96, 1.02))
SAD = replace(ROOM, sun_color=(0.16, 0.20, 0.34), sky_color=(0.24, 0.27, 0.42), bounce=(0.08, 0.08, 0.12), card_sun=(0.66, 0.68, 0.84), card_shade=(0.56, 0.58, 0.76), exposure=1.25)
FLASH = replace(K.STORM, sun_color=(1.7, 2.0, 2.9), sky_color=(0.42, 0.50, 0.84), sky_horizon=(0.42, 0.48, 0.66), sky_zenith=(0.14, 0.18, 0.34), cloud=0.9, cloud_lit=(0.74, 0.80, 0.96), cloud_shade=(0.20, 0.23, 0.38), card_sun=(0.92, 0.96, 1.14), card_shade=(0.66, 0.70, 0.92))
WINTER = replace(NOON, sun=(-0.80, 0.42, 0.46), sun_color=(3.1, 2.15, 1.25), sky_color=(0.50, 0.58, 0.80), exposure=0.86, fog=(0.84, 0.78, 0.70), fog_density=0.0045, sky_horizon=(0.90, 0.88, 0.82), sky_zenith=(0.42, 0.58, 0.80), cloud=0.3)
WET = replace(NOON, sun=(-0.3, 0.8, 0.5), sun_color=(0.9, 0.95, 1.05), sky_color=(0.78, 0.86, 1.02), fog=(0.52, 0.58, 0.64), fog_density=0.013, sky_horizon=(0.58, 0.63, 0.68), sky_zenith=(0.34, 0.40, 0.48), cloud=1.0, cloud_lit=(0.62, 0.66, 0.72), cloud_shade=(0.34, 0.38, 0.45), card_sun=(0.84, 0.88, 0.94), card_shade=(0.72, 0.77, 0.86), saturation=0.98)
MOON = replace(K.STORM, sun=(0.4, 0.6, 0.6), cloud=0.25, fog_density=0.0085, fog=(0.11, 0.15, 0.27))
COURT = replace(ROOM, sun=(0.05, 0.95, 0.25), sun_color=(0.9, 0.75, 0.55), sky_color=(1.55, 1.38, 1.18), bounce=(0.62, 0.50, 0.40), exposure=1.08, card_sun=(1.0, 0.96, 0.91), card_shade=(0.92, 0.88, 0.85), bloom=0.35)
HALL = replace(NOON, sun=(-0.30, 0.62, 0.72), fog=(0.90, 0.85, 0.74), fog_density=0.009)
KALI = replace(NIGHT, sun_color=(0.32, 0.40, 0.70), sky_color=(0.17, 0.19, 0.38), fog=(0.14, 0.11, 0.17), fog_density=0.010, sky_horizon=(0.30, 0.22, 0.32), card_sun=(0.84, 0.80, 0.94), card_shade=(0.68, 0.64, 0.82), exposure=1.35)
NIGHTFIRE = replace(K.STORM, sun_color=(0.36, 0.46, 0.84), cloud=0.5, fog_density=0.0062)

for n_, r_ in {"wife2": dict(like="wife"), "clerk": dict(like="satyendra", top="7a6a52", glasses="round", beard="", hair="2b2522", trim="8a2a2a"), "lawyer": dict(skin="c98f60", hair="17110f", wear="gown", top="20222a", beard="moustache", shoes="17181d"), "lawyer2": dict(skin="e2b48a", hair="6a6660", wear="gown", top="20222a", glasses="round", shoes="17181d"), "claimant_done": dict(like="claimant")}.items():
    stick.CAST[n_] = stick.look(n_, dict(r_))
JURY = ("proja", "bou", "villager3", "clerk", "villager5", "bou2", "villager2", "chacha", "villager4", "satyendra")


def rain(s, n, box, long=0.30, seed=3, glow=0.35, w=0.004, wind=0.05):
    g = R(seed); o = Shape(); x0, x1, y0, y1, z0, z1 = box
    for _ in range(n): p = np.array((g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(z0, z1))); o.tube([p, p + (wind, long, 0)], w, "b7cbe6", n=3, glow=glow)
    s.items.append((o.done(), np.eye(4)))


def bolt(s, a, b, seed=2):
    g = R(seed); o = Shape(); a, b = np.asarray(a, float), np.asarray(b, float); q = [a + (b - a) * u + g.normal(0, 1, 3) * (3.4 * sin(pi * u) + 0.4, 1.5, 0.3) for u in np.linspace(0, 1, 15)]
    o.tube(q, np.linspace(0.65, 0.22, 15), "eaf1ff", n=5, glow=4.0)
    for i in (4, 7, 10): d = g.normal(0, 1, 3) * (9, 1, 0) + (0, -9, 0); o.tube([q[i] + d * u + g.normal(0, 0.8, 3) * u for u in np.linspace(0, 1, 7)], np.linspace(0.30, 0.06, 7), "dfe8ff", n=4, glow=3.0)
    s.items.append((o.done(), np.eye(4)))


def mist(s, n, box, r=(1.5, 4), c=(0.6, 0.66, 0.78), a=0.12, seed=4):
    g = R(seed); s.puffs += [((g.uniform(box[0], box[1]), g.uniform(box[2], box[3]), g.uniform(box[4], box[5])), g.uniform(*r), c, a) for _ in range(n)]


def smoke(s, p, h=9, n=46, seed=6, c=(0.42, 0.41, 0.44), a=0.20, drift=(1.6, 0, -0.5)):
    g = R(seed)
    for i in range(n): u = (i + g.random()) / n; s.puffs.append((tuple(np.asarray(p) + np.asarray(drift) * u * u * 2 + (g.normal(0, 0.25 + 0.6 * u), u * h, g.normal(0, 0.2 + 0.5 * u))), 0.35 + 1.35 * u, tuple(np.asarray(c) * (0.75 + 0.45 * u)), a * (1 - u * 0.75)))


def tongue(o, p, h, w, t, c, right, seed):
    """One flame: a soft-edged leaf that licks upward, white-gold at the root and red at the tip."""
    u = np.linspace(0, 1, 15); g = R(seed); a, b = g.uniform(0, 6.3, 2); sway = (0.20 * np.sin(u * 4.2 + t * 6 + a) + 0.10 * np.sin(u * 9 - t * 9 + b)) * u ** 1.2 * w * 2.2
    wd = w * np.clip(1.15 * (u + 0.10) ** 0.45 * (1 - u) ** 0.80 * (1 + 0.22 * np.sin(u * 11 + b)), 0.0, 2); v = np.linspace(-1, 1, 5)
    q = np.asarray(p, float) + right * (sway[:, None, None] + (wd[:, None] * v)[..., None]) + np.array((0, 1, 0)) * (u * h)[:, None, None]; k = len(o.v); o.grid(q, "ffffff", "cloth", tile=1e6)
    U = np.repeat(u, 5)[:, None]; E = np.abs(np.tile(v, 15))[:, None] ** 2; root, mid, tip = (lin(x) for x in c); m = np.clip(U * 0.95 + 0.42 * E, 0, 1)
    o.v[k][:, 8:11] = np.where(m < 0.5, root * (1 - m * 2) + mid * m * 2, mid * (2 - m * 2) + tip * (m * 2 - 1)); o.v[k][:, 3:6] = (0, 0.3, 0.95)


def blaze(s, t, k=1.0, lamp=True, cover=0.5):
    """The whole pyre on fire: tongues out of the gaps between the logs, along the poles and behind the cloth."""
    o, g = Shape(), R(9); d = np.subtract(s.cam[1], s.cam[0]) * (1, 0, 1); fw = norm(d); rt = norm(np.cross(fw, (0, 1, 0)))
    H_, M_, C_ = ("ff7a18", "f2500f", "b3200a"), ("ffb52e", "ff8a1c", "ee4d10"), ("fff2b0", "ffd050", "ff9a24")
    def lick(x, y, z, h, w, i):
        p = np.array((x, y, z))
        for c, sc, dz in ((H_, 1.0, 0.0), (M_, 0.70, -0.035), (C_, 0.40, -0.07)): tongue(o, p + fw * dz, h * sc, w * sc, t, c, rt, i)
    for i in range(13): lick(-1.12 + 0.187 * i, 1.0 + 0.04 * g.random(), -0.46 - 0.08 * (i % 2), k * (0.85 + 0.75 * sin(pi * (i + 0.5) / 13) * g.uniform(0.7, 1.15)), 0.17 * k ** 0.5, i)
    for i in range(12): lick(-1.05 + 0.19 * i + g.normal(0, 0.04), g.uniform(0.18, 0.62), 0.63, k * cover * g.uniform(0.55, 1.15), 0.105, 40 + i)
    for i in range(4): lick((-1.2, 1.2)[i % 2], 0.35 + 0.3 * (i // 2), 0.15 - 0.45 * (i // 2), k * 0.75, 0.13, 70 + i)
    s.items.append((o.done(), np.eye(4)))
    s.puffs += [((0, 1.45, -0.8), 2.1 * k, (1.0, 0.46, 0.12), 0.22), ((0, 0.9, 0.9), 1.5 * k, (1.0, 0.42, 0.10), 0.10)]
    for i in range(70): u = g.random(); s.puffs.append(((g.normal(0, 0.55 + 0.5 * u), 1.1 + 2.8 * u * k, g.normal(-0.3, 0.3)), g.uniform(0.010, 0.022), (1.0, 0.72, 0.28), 1.0 - 0.7 * u))
    if lamp: s.lamps += [((0, 1.7, 1.35), (4.4 * k, 2.0 * k, 0.65 * k), 8.0), ((0, 2.2, -1.4), (3.4 * k, 1.5 * k, 0.45 * k), 7.0)]


def coals():
    s, g = Shape(), R(2)
    for i in range(130): s.ball((g.uniform(-1.05, 1.05), g.uniform(0.05, 0.75), g.uniform(-0.5, 0.60)), g.uniform(0.02, 0.05), ("ff6a1e", "ffa030", "d93a12")[i % 3], n=5, glow=2.0)
    return s.done()


def paper(lines, w=900, h=640):
    """A telegram form of the Indian Telegraph Department."""
    sf = cr.ImageSurface(cr.FORMAT_ARGB32, w, h); k = cr.Context(sf); k.set_source_rgb(0.80, 0.70, 0.48); k.paint(); g = R(3)
    for _ in range(900): k.set_source_rgba(0.45, 0.32, 0.15, g.uniform(0.02, 0.08)); k.arc(g.uniform(0, w), g.uniform(0, h), g.uniform(1, 16), 0, 7); k.fill()
    k.set_source_rgb(0.42, 0.16, 0.10); k.set_line_width(5); k.rectangle(28, 28, w - 56, h - 56); k.stroke(); k.set_line_width(2); k.rectangle(38, 38, w - 76, h - 76); k.stroke(); k.move_to(60, 175); k.line_to(w - 60, 175); k.stroke()
    for y in (300, 400, 500): k.set_source_rgba(0.42, 0.16, 0.10, 0.45); k.set_line_width(1.5); k.move_to(80, y); k.line_to(w - 80, y); k.stroke()
    k.set_source_rgba(0.25, 0.20, 0.42, 0.55); k.set_line_width(5); k.arc(w - 150, h - 140, 68, 0, 7); k.stroke(); k.arc(w - 150, h - 140, 50, 0, 7); k.stroke()
    sf.flush(); a = np.frombuffer(sf.get_data(), "u1").reshape(h, w, 4)[:, :, [2, 1, 0, 3]].copy(); from PIL import Image; im = Image.fromarray(a)
    for t, sz, y, c in lines: m = lettering.letters(t, sz); im.paste(Image.new("RGBA", m.size, c), (int(w / 2 - m.width / 2), y), m)
    return np.asarray(im).copy()


def _blinks(t): return any(((q * 0.37 + 0.31 * sin(q * 0.21)) % 1.0) < 0.05 for n in range(3, 15) for q in (t + n * 1.7,))


CALM = next(t for t in np.arange(0, 2400) / 6 if not _blinks(t))  # a moment at which nobody blinks


def stage(kit, cam, mood):
    kit["world"].mood = mood; s = Stage(cam, CALM); s.lamps = []; return s


def ring(s, who, spots, pose, tgt, seed=0):
    r = norm(np.cross(np.subtract(s.cam[1], s.cam[0]), (0, 1, 0)))
    for j, (x, z) in enumerate(sorted(spots, key=lambda q: -np.linalg.norm(np.subtract((q[0], 0, q[1]), np.asarray(s.cam[0]) * (1, 0, 1))))):
        if np.hypot(x - s.cam[0][0], z - s.cam[0][2]) < 2.3: continue
        q = R(j * 13 + seed); w = who[int(q.integers(len(who)))]; d = np.array((tgt[0] - x, 0, tgt[1] - z)); s.person(w, pose(j, float(np.clip(norm(d) @ r, -1, 1)) * 0.75), (x, 0, z), name=f"{w}{j}{seed}")


# ---- the shots ----------------------------------------------------------------------------------------------------
SHOTS = []


def shot(line, place, word, t=1.0):
    def keep_(f): SHOTS.append((f.__name__, line, place, word, t, f)); return f
    return keep_


# 4 ---------------------------------------------------------------------------------------------------------------
def aboard(s, sick=0.4):
    C = (0, 0.02, -1.6)
    s.person("wife", P(y=-0.38, turn=-0.55, mouth="sad" if sick > 0.5 else "flat", brow=0.9, hl=(-0.30, -0.18), hr=(0.12, -0.35)), (0.60, 0.70, -1.75), shadow=False)
    s.person("prince", P(y=-0.38, turn=-0.15, lean=-0.10, roll=-0.10, mouth="sad", brow=1.0, lids=0.50, hl=(-0.05, -0.28), hr=(0.10, -0.24), sweat=0.6), (-0.56, 0.70, -1.72), shadow=False)
    s.person("doctor", P(y=-0.38, turn=0.5, mouth="flat", brow=0.7), (-1.35, 0.70, -1.78), shadow=False); s.person("satyendra", P(y=-0.38, turn=-0.3, mouth="flat"), (1.75, 0.70, -1.82), shadow=False)


@shot(4, "rail", "1909 সাল।")
def s4a(kit, t):
    s = stage(kit, ((1.0, 3.3, 8.0), (-2.75, 2.35, -1.9), 54), DAY); s.items.append((kit["train"], mat((0, 0.02, -1.6)))); aboard(s)
    s.person("mashalchi", P(turn=-0.5, hl=(-0.30, -0.10)), (-3.55, 0.70, -1.6), shadow=False); smoke(s, (-5.92, 2.55, -1.6), 4.5, 40, c=(0.93, 0.93, 0.95), a=0.42, drift=(2.6, 0, 0)); mist(s, 26, (-60, 40, -14, -2, -70, -26), (6, 13), (0.92, 0.94, 0.97), 0.16); return s


@shot(4, "rail", "অসুস্থ শরীরে")
def s4b(kit, t):
    s = stage(kit, ((0.10, 2.02, 1.95), (0.02, 1.95, -1.7), 50), DAY); s.items.append((kit["train"], mat((0, 0.02, -1.6)))); aboard(s, 1); mist(s, 14, (-60, 40, -14, -2, -70, -26), (6, 13), (0.92, 0.94, 0.97), 0.14); return s


# 5
def bedside(s, dead):
    if not dead: s.person("prince", P(turn=0.55, mouth="sad", brow=1.0, lids=0.45, hl=(-0.03, -0.60), hr=(0.03, -0.60), sweat=0.8), (0.93, 0.995, -1.06), tilt=pi / 2, shadow=False, contact=0)
    s.items.append((s.kit["blanket"] if not dead else s.kit["white"], mat((0.02, 0.665, -1.05), s=(1, 1.85 if not dead else 1.15, 1.12))))


@shot(5, "room", "তিন সপ্তাহের মাথায়")
def s5a(kit, t):
    s = stage(kit, ((0.10, 2.15, 2.95), (-0.12, 1.22, -1.2), 54), ROOM); s.kit = kit
    s.person("wife", P(turn=0.55, nod=-0.6, mouth="sad", brow=1.0, hl=(-0.05, -0.12), hr=(0.10, -0.12), tear=0.5), (-0.52, 0, -1.80)); s.person("doctor", P(turn=-0.5, nod=-0.7, mouth="flat", brow=0.9, hl=(-0.20, -0.36), hr=(0.12, -0.40)), (0.36, 0, -1.85)); s.person("satyendra", P(turn=-0.55, nod=-0.4, mouth="flat", brow=0.5), (1.12, 0, -1.90))
    bedside(s, False); lampstand(s, kit, True); return s


def lampstand(s, kit, on):
    s.items.append((kit["lamp"][0 if on else 1], mat((-1.55, 0.70, -0.30))))
    if on: s.lamps.append(((-1.5, 1.35, -0.05), (3.2, 2.0, 0.95), 5.0))
    s.puffs += T.fire((2.60, 0.20, -0.60), 1.3, 0.42 if on else 0.16, 3, 26); s.lamps.append(((2.2, 0.55, -0.45), (3.6, 1.5, 0.45) if on else (0.9, 0.35, 0.1), 4.0))


@shot(5, "room", "তিনি আর নেই।")
def s5b(kit, t):
    s = stage(kit, ((-0.45, 2.0, 2.95), (-0.04, 1.20, -1.2), 54), SAD); s.kit = kit
    s.person("wife", P(turn=0.45, nod=-0.8, mouth="sad", brow=1.0, eyes="shut", hl=(-0.12, 0.14), hr=(0.13, 0.12), tear=1.0), (-0.62, 0, -1.80)); s.person("doctor", P(turn=-0.3, nod=-0.9, mouth="sad", eyes="shut", brow=1.0, hl=(-0.10, -0.45), hr=(0.10, -0.45)), (0.20, 0, -1.88)); s.person("satyendra", P(turn=-0.35, mouth="flat", brow=0.6, hr=(0.10, -0.12), hl=(-0.30, -0.45), prop="telegram"), (0.98, 0, -1.72))
    bedside(s, True); lampstand(s, kit, False); s.puffs += [((-1.55 + 0.02 * sin(i), 1.12 + 0.05 * i, -0.30), 0.03 + 0.006 * i, (0.7, 0.72, 0.8), 0.32 - 0.02 * i) for i in range(12)]; return s


# 6, 7 ------------------------------------------------------------------------------------------------------------
def bearers(s, m, who=("porter", "mashalchi2", "porter2", "doctor2"), y=1.30, mouth="flat", names="b"):
    """Four men under the poles; the matrix m carries the bier."""
    pts = [((m @ (x, 0, z, 1))[:3], w) for (x, z), w in zip(((-1.18, -0.36), (1.18, -0.36), (-1.18, 0.36), (1.18, 0.36)), who)]
    for (p, w) in sorted(pts, key=lambda q: -np.linalg.norm(q[0] - np.asarray(s.cam[0]))): s.person(w, P(turn=-0.55, nod=-0.3, mouth=mouth, brow=0.5, hl=(-0.13, 0.10), hr=(0.15, 0.08)), (p[0], 0, p[2]), name=w + names)


for n_, r_ in {"mashalchi2": dict(like="mashalchi", skin="a06a40", style="short", top="cfc6ae", beard="moustache", beard_color="17110f"), "porter2": dict(like="porter", skin="c89062", hat_color="3b4a6b", top="5a4a3a"), "doctor2": dict(like="mashalchi", skin="c48a58", style="curly", trim="4f5a4a", beard="")}.items(): stick.CAST[n_] = stick.look(n_, dict(r_))


@shot(6, "darjeeling", "সেই রাতেই তাঁকে")
def s6a(kit, t):
    s = stage(kit, ((3.55, 2.35, 7.9), (0.75, 1.62, 1.2), 50), K.STORM); m = mat((1.05, 1.24, 2.45), 0.62); s.items += [(kit["bier"], m), (kit["white"], m @ mat((0, 0.10, 0)))]
    bearers(s, m); p = (-0.85, 0, 1.35); s.person("mashalchi", P(turn=0.2, hl=(-0.40, 0.14), mouth="flat", brow=0.6, nod=-0.2), p); flame(s, kit, hand(s.cam, "mashalchi", p, (-0.40, 0.14)), t, 0.46, 1, lamp=(6.0, 2.8, 1.0), reach=8)
    q = (2.75, 0, 1.0); s.person("satyendra", P(turn=-0.4, mouth="flat", brow=0.4, hr=(0.38, -0.05), prop="lantern"), q); s.lamps.append(((2.9, 1.2, 1.5), (2.0, 1.2, 0.45), 5)); s.person("doctor", P(turn=-0.4, nod=-0.5, mouth="sad", brow=0.8), (2.05, 0, 0.3)); mist(s, 14, (-24, 10, -3, 2, -34, -10), (3, 7), (0.30, 0.38, 0.56), 0.13); return s


@shot(6, "darjeeling", "শ্মশানে নেওয়া হয়।")
def s6b(kit, t):
    s = stage(kit, ((1.75, 2.15, 2.75), (0.0, 1.12, -0.25), 50), K.STORM); m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["white"], m @ mat((0, 0.10, 0)))]
    for w, p, tn in (("porter", (-1.55, 0, -1.25), 0.4), ("satyendra", (1.35, 0, -1.55), -0.4), ("doctor", (0.62, 0, -1.7), -0.2)): s.person(w, P(turn=tn, nod=-0.8, mouth="sad", brow=0.8, lids=0.35, hl=(-0.06, -0.34), hr=(0.08, -0.34)), p)
    p = (-0.55, 0, -1.05); s.person("mashalchi", P(turn=0.3, nod=-0.6, mouth="flat", brow=0.6, hl=(-0.42, 0.12)), p); flame(s, kit, hand(s.cam, "mashalchi", p, (-0.42, 0.12)), t, 0.46, 1, lamp=(3.6, 1.8, 0.75), reach=8); mist(s, 14, (-24, 10, -3, 2, -34, -10), (3, 7), (0.30, 0.38, 0.56), 0.13); return s


def flee(s, who, p, way, t, seed=0): s.person(who, stick.walk(t + seed * 0.21, P(mouth="shout", eyes="wide", lift=1, lids=0, sweat=0.8), rate=2.6, stride=0.42, turn=0.85 * way).__class__(**{**stick.walk(t + seed * 0.21, P(mouth="shout", eyes="wide", lift=1, lids=0, sweat=0.8), rate=2.6, stride=0.42, turn=0.85 * way).__dict__, "hl": (-0.30, 0.34 + 0.05 * sin(seed)), "hr": (0.32, 0.30), "lean": 0.16 * way}), (p[0], float(K.hill(p[0], p[2])), p[2]), name=f"{who}{seed}")


@shot(7, "darjeeling", "হঠাৎ ভয়ংকর ঝড়!")
def s7a(kit, t):
    s = stage(kit, ((2.6, 1.75, 5.6), (-0.15, 1.95, -0.6), 54), FLASH); m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["white"], m @ mat((0, 0.10, 0)))]; bolt(s, (-55, 78, -128), (-66, 14, -120)); bolt(s, (-20, 80, -150), (-34, 40, -140), 5); rain(s, 900, (-7, 6, 0, 7, -7, 4.6), 0.42, w=0.0045, wind=0.16)
    for i, (w, p, d) in enumerate((("porter", (-1.30, 0, -1.9), -1), ("doctor", (1.05, 0, -1.6), 1), ("satyendra", (1.40, 0, 1.15), 1), ("mashalchi2", (-1.75, 0, -0.75), -1))): flee(s, w, p, d, 0.18, i)
    s.lamps = [((0, 4.5, 2.5), (1.6, 1.9, 2.6), 12)]; return s


@shot(7, "darjeeling", "সবাই দৌড়ে পালাল।")
def s7b(kit, t):
    s = stage(kit, ((-1.35, 2.35, 3.1), (0.10, 1.0, -0.35), 52), replace(K.STORM, exposure=1.6)); m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["white"], m @ mat((0, 0.10, 0)))]; rain(s, 1300, (-4, 4, 0, 5, -5, 2.6), 0.36, 8, 0.5, 0.0035, 0.13)
    g = R(3); s.puffs += [((g.uniform(-1.0, 1.0), 1.06 + 0.2 * g.random(), g.uniform(-0.3, 0.4)), 0.022, (0.8, 0.88, 1.0), 0.6) for _ in range(70)] + [((g.uniform(-3, 3), 0.05, g.uniform(-2, 2)), 0.05, (0.7, 0.8, 0.95), 0.35) for _ in range(90)]
    s.items.append((kit["torch"], mat((-1.25, 0.07, 1.15), 0.5, 0, 1.52))); s.puffs += [((-1.7 + 0.03 * sin(i * 2), 0.15 + 0.07 * i, 1.35), 0.06 + 0.014 * i, (0.72, 0.76, 0.85), 0.35 - 0.02 * i) for i in range(14)]
    for i, (w, p, d) in enumerate((("satyendra", (1.2, 0, -4.2), 1), ("doctor", (2.75, 0, -5.0), 1))): flee(s, w, p, d, 0.3, i)
    s.lamps = [((0.5, 3.4, 1.8), (1.5, 1.8, 2.5), 7)]; mist(s, 16, (-14, 10, -1, 3, -22, -6), (2, 5), (0.40, 0.48, 0.66), 0.14); return s


# 8, 9
@shot(8, "darjeeling", "খাটিয়া খালি!")
def s8a(kit, t):
    s = stage(kit, ((0.45, 4.35, 3.55), (0.02, 0.98, -0.30), 52), K.STORM); m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["heap"], mat((-0.62, T.PYRE + 0.12, 0.05)))]
    L_ = (("porter", (-1.65, 0, -0.85), 0.5), ("doctor", (0.55, 0, -1.35), -0.1), ("satyendra", (1.55, 0, -0.75), -0.5), ("mashalchi", (-0.55, 0, -1.25), 0.2))
    for w, p, tn in L_: s.person(w, P(turn=tn, nod=-0.6, eyes="wide", mouth="o", lift=1, brow=0.7, gaze=(tn * 0.6, -0.9), hl=(-0.42, 0.12) if w == "mashalchi" else (-0.14, 0.14), hr=(0.15, 0.14) if w != "mashalchi" else (0.30, -0.3)), p)
    flame(s, kit, hand(s.cam, "mashalchi", L_[3][1], (-0.42, 0.12)), t, 0.46, 1, lamp=(4.4, 2.2, 0.9), reach=8); return s


@shot(8, "darjeeling", "রাজকুমারের লাশ নেই!")
def s8b(kit, t):
    s = stage(kit, ((0.45, 1.85, 2.55), (-0.02, 1.52, -1.3), 50), K.STORM); m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["heap"], mat((-0.62, T.PYRE + 0.12, 0.05)))]
    s.person("porter", P(turn=0.5, eyes="wide", mouth="shout", lift=1, hr=(0.34, 0.10), hl=(-0.20, 0.30)), (-1.22, 0, -1.85)); s.person("satyendra", P(turn=-0.45, eyes="wide", mouth="teeth", lift=1, brow=0.8, sweat=1, hl=(-0.13, 0.20), hr=(0.14, 0.22)), (0.80, 0, -1.45))
    p = (-0.28, 0, -1.25); s.person("mashalchi", P(turn=0.4, eyes="wide", mouth="shout", lift=1, sweat=1, hl=(-0.44, 0.16), hr=(0.42, -0.02)), p); flame(s, kit, hand(s.cam, "mashalchi", p, (-0.44, 0.16)), t, 0.46, 1, lamp=(3.2, 1.6, 0.7), reach=8); return s


@shot(9, "darjeeling", "অন্য একটা লাশ")
def s9a(kit, t):
    s = stage(kit, ((-0.7, 2.10, 8.6), (0.98, 1.36, 0.0), 50), replace(K.STORM, exposure=1.6)); m = mat((0.95, 1.02, 1.55), -0.42); s.items += [(kit["plank"], m), (kit["ochre"], m @ mat((0, 0.05, 0)))]
    a, b = ((m @ (x, 0, 0, 1))[:3] for x in (-1.32, 1.32))
    s.person("porter2", P(turn=-0.5, mouth="flat", brow=0.8, gaze=(-0.6, 0), hl=(-0.22, -0.10), hr=(0.24, -0.10)), (b[0], 0, b[2])); s.person("doctor2", P(turn=-0.5, mouth="flat", brow=0.8, gaze=(0.7, 0.1), hl=(-0.22, -0.10), hr=(0.24, -0.10)), (a[0], 0, a[2]))
    s.person("satyendra", P(turn=0.5, mouth="m", brow=-0.4, hl=(-0.10, 0.02), hr=(0.42, 0.10), lids=0.25), (-0.10, 0, -1.25)); p = (0.95, 0, -1.4); s.person("mashalchi", P(turn=0.45, mouth="flat", brow=0.9, eyes="wide", hl=(-0.40, 0.12)), p); flame(s, kit, hand(s.cam, "mashalchi", p, (-0.40, 0.12)), t, 0.46, 1, lamp=(5.0, 2.4, 0.95), reach=9)
    s.items.append((kit["bier"], mat((0, T.PYRE + 0.03, 0)))); mist(s, 40, (-6, 7, 0, 1.6, -7, 0.4), (0.8, 2.2), (0.46, 0.53, 0.70), 0.16); s.lamps.append(((1.0, 2.3, 3.2), (1.0, 0.9, 1.0), 5)); return s


@shot(9, "darjeeling", "জোগাড় করে আনে।")
def s9b(kit, t):
    s = stage(kit, ((-1.15, 2.05, 2.3), (0.05, 1.12, -0.35), 50), K.STORM); m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["ochre"], m @ mat((0, 0.10, 0)))]
    s.person("porter", P(turn=0.6, mouth="flat", brow=0.8, gaze=(1, 0), eyes="wide"), (-1.05, 0, -1.55)); s.person("satyendra", P(turn=-0.15, mouth="m", brow=-0.2, lids=0.2, hr=(0.10, 0.08), hl=(-0.28, -0.42)), (0.72, 0, -1.35)); s.person("doctor", P(turn=-0.6, mouth="sad", brow=1, gaze=(-1, 0), sweat=1), (1.50, 0, -1.65))
    p = (-0.22, 0, -1.30); s.person("mashalchi", P(turn=0.5, mouth="m", brow=0.9, eyes="wide", gaze=(0.8, -0.2), hl=(-0.42, 0.12)), p); flame(s, kit, hand(s.cam, "mashalchi", p, (-0.42, 0.12)), t, 0.46, 1, lamp=(3.4, 1.7, 0.75), reach=8); mist(s, 14, (-5, 6, 0, 1.0, -7, -2.6), (0.8, 2.0), (0.46, 0.53, 0.70), 0.14); return s


# 10, 11
def on_pyre(s, kit): m = mat((0, T.PYRE + 0.03, 0)); s.items += [(kit["bier"], m), (kit["ochre"], m @ mat((0, 0.10, 0)))]


@shot(10, "morning", "পরদিন সকালে")
def s10a(kit, t):
    s = stage(kit, ((0.75, 1.95, 5.1), (-0.28, 1.35, -0.4), 50), DAWN); on_pyre(s, kit); p = (-1.02, 0, 1.05); s.person("mashalchi", P(turn=0.6, nod=-0.4, mouth="flat", brow=0.8, hr=(0.46, -0.30), lean=0.12), p); h = hand(s.cam, "mashalchi", p, (0.46, -0.30)); flame(s, kit, h, t, 0.40, 1, tilt=-1.0, lamp=(3.0, 1.4, 0.5), reach=4)
    for i in range(3): s.puffs += T.fire((-0.95 + 0.22 * i, 0.22 + 0.1 * i, 0.55), t + i, 0.55 - 0.1 * i, i, 30)
    for w, q, tn in (("satyendra", (1.30, 0, -1.75), -0.3), ("doctor", (0.50, 0, -1.95), -0.1), ("porter", (-1.05, 0, -1.80), 0.3), ("porter2", (2.1, 0, -1.9), -0.4)): s.person(w, P(turn=tn, nod=-0.7, mouth="sad", brow=0.8, lids=0.3, hl=(-0.05, -0.32), hr=(0.07, -0.32)), q)
    smoke(s, (-0.8, 0.9, 0.3), 4, 22, a=0.13); mist(s, 24, (-50, 40, -12, 0, -80, -30), (6, 13), (0.98, 0.88, 0.82), 0.16); return s


@shot(10, "morning", "সেই লাশটাই")
def s10b(kit, t):
    s = stage(kit, ((1.55, 1.80, 3.15), (0.0, 1.22, -0.1), 50), replace(DAWN, exposure=0.80)); on_pyre(s, kit); s.items.append((kit["coals"], np.eye(4))); blaze(s, t, 0.85, cover=0.42); smoke(s, (0.1, 1.9, -0.3), 5, 34, a=0.18); mist(s, 14, (-50, 40, -12, 0, -80, -30), (6, 13), (0.98, 0.88, 0.82), 0.15)
    for w, q, tn in (("satyendra", (1.75, 0, -2.3), -0.4), ("porter", (-1.65, 0, -2.2), 0.4)): s.person(w, P(turn=tn, nod=-0.5, mouth="sad", brow=0.8, lids=0.3), q)
    return s


@shot(10, "morning", "পোড়ানো হয়।")
def s10c(kit, t):
    s = stage(kit, ((3.1, 2.5, 7.1), (-0.45, 2.75, -1.0), 54), DAWN); on_pyre(s, kit); s.items.append((kit["coals"], np.eye(4))); blaze(s, t + 0.4, 1.35, cover=0.6); smoke(s, (0.1, 2.0, -0.3), 11, 70, a=0.24); mist(s, 24, (-50, 40, -12, 0, -80, -30), (6, 13), (0.98, 0.88, 0.82), 0.15)
    for w, q, tn in (("satyendra", (2.35, 0, -0.6), -0.6), ("doctor", (2.85, 0, 0.6), -0.6), ("porter", (-2.25, 0, -0.9), 0.6), ("mashalchi", (-2.45, 0, 0.5), 0.6), ("porter2", (-1.6, 0, -2.3), 0.3), ("doctor2", (1.5, 0, -2.4), -0.3)): s.person(w, P(turn=tn, nod=-0.4, mouth="sad", brow=0.8, lids=0.25, hl=(-0.05, -0.32), hr=(0.07, -0.32)), q)
    return s


@shot(11, "morning", "বাড়িতে জানানো হলো,")
def s11a(kit, t):
    s = stage(kit, ((0.30, 1.75, 6.15), (0.28, 1.50, 0.0), 50), DAWN); on_pyre(s, kit); s.items.append((kit["coals"], np.eye(4))); blaze(s, t + 0.8, 0.85); smoke(s, (0.1, 1.8, -0.3), 9, 60, a=0.22); mist(s, 14, (-50, 40, -12, 0, -80, -30), (6, 13), (0.98, 0.88, 0.82), 0.15)
    s.person("satyendra", P(turn=0.55, mouth="a", brow=-0.2, hr=(0.44, -0.12), hl=(-0.28, -0.44), prop="telegram"), (-0.42, 0, 2.45)); s.person("porter", P(turn=-0.55, mouth="flat", brow=0.4, hl=(-0.34, -0.22), nod=-0.2), (0.98, 0, 2.35)); return s


@shot(11, "morning", "দাহ শেষ।")
def s11b(kit, t):
    s = stage(kit, ((0.0, 1.60, 4.6), (0.0, 1.55, 0.0), 46), DAWN); on_pyre(s, kit); s.items.append((kit["coals"], np.eye(4))); blaze(s, t + 1.2, 0.8); s.lamps = s.lamps[1:]; smoke(s, (0.1, 1.8, -0.3), 9, 60, a=0.22); mist(s, 14, (-50, 40, -12, 0, -80, -30), (6, 13), (0.98, 0.88, 0.82), 0.15)
    s.cards.append(Card(paper([("টেলিগ্রাম", 62, 78, "#6b2a1a"), ("দার্জিলিং, মে 1909", 34, 196, "#6b2a1a"), ("কুমার আর নেই।", 66, 292, "#231a2c"), ("দাহ শেষ।", 84, 420, "#231a2c")]), (0.0, 1.36, 2.9), (0.60, 0.43), 0.0, shadow=False, tilt=0.05, contact=0, name="paper")); return s


# 12, 13 -----------------------------------------------------------------------------------------------------------
YOGI = (0.0, 0.10, 2.35)


def yogi(s, kit, t, pose=None, k=0.42):
    s.items += [(kit["seat"], mat((0, 0.02, 2.35)))]; s.person("sannyasi", pose or P(y=-0.52, turn=0.05, hl=(-0.24, -0.47), hr=(0.24, -0.47), fl=(-0.04, 0.10), fr=(0.04, 0.10), mouth="flat", lids=0.08), YOGI)
    if k: s.puffs += T.fire((0.86, 0.10, 2.75), t, k, 5, 30); s.lamps.append(((0.8, 0.6, 3.0), (2.2, 1.0, 0.3), 3.5))


def river(s, kit, n=3):
    for p, y in (((-2.0, -2.85, 14.5), 0.25), ((6.6, -2.85, 19.0), -0.5), ((-9, -2.85, 12), 2.9))[:n]: s.items.append((kit["boat"], mat(p, y)))


STROLL = (("villager5", (-3.3, 0, 0.6), 0.6), ("satyendra", (3.35, 0, 0.3), -0.6), ("bou", (-4.5, 0, 1.2), 0.6), ("khoka", (-2.55, 0, 1.5), 0.7), ("villager3", (4.6, 0, 1.3), -0.6), ("proja", (2.5, 0, -0.5), -0.5), ("clerk", (-1.9, 0, -0.7), 0.5), ("chacha", (5.8, 0, 0.0), -0.7))


@shot(12, "bund", "প্রায় বারো বছর পর।")
def s12a(kit, t):
    s = stage(kit, ((5.6, 0.3, 32.0), (0.25, 2.9, 0.0), 44), WINTER); river(s, kit); yogi(s, kit, t)
    for w, p, tn in STROLL: s.person(w, P(turn=tn * 0.8, mouth="flat"), p)
    s.person("mahut", P(turn=-0.5, hr=(0.40, 0.05)), (8.35, -2.32, 20.0), shadow=False); return s


@shot(12, "bund", "এসে বসলেন এক সন্ন্যাসী।")
def s12b(kit, t):
    s = stage(kit, ((1.9, 1.75, 7.6), (0.15, 1.45, 0.4), 50), WINTER); yogi(s, kit, t)
    for w, p, tn in STROLL[:8]: s.person(w, P(turn=tn, nod=-0.3, mouth=("o", "flat")[len(w) % 2], eyes="wide" if len(w) % 2 else "dot", lift=0.5), p)
    return s


@shot(13, "bund", "গায়ে ছাই, মাথায় জটা।")
def s13a(kit, t):
    s = stage(kit, ((0.62, 1.12, 4.55), (0.05, 0.98, 2.3), 50), WINTER); yogi(s, kit, t, P(y=-0.52, turn=0.0, hl=(-0.24, -0.47), hr=(0.13, 0.02), fl=(-0.04, 0.10), fr=(0.04, 0.10), mouth="flat", lids=0.05)); [s.person(w, P(turn=tn, nod=-0.3, mouth="flat"), p) for w, p, tn in STROLL[:4]]; return s


@shot(13, "bund", "রোদ-বৃষ্টিতে")
def s13b(kit, t):
    s = stage(kit, ((1.25, 1.45, 6.1), (0.05, 1.12, 1.2), 50), WET); yogi(s, kit, t, P(y=-0.52, turn=0.0, hl=(-0.24, -0.47), hr=(0.24, -0.47), fl=(-0.04, 0.10), fr=(0.04, 0.10), mouth="flat", eyes="shut"), 0); rain(s, 1100, (-4, 5, 0, 5, -5, 5.2), 0.34, 5, 0.25, 0.0035, 0.06); g = R(3); s.puffs += [((g.uniform(-4, 4), 0.05, g.uniform(-2, 4)), 0.05, (0.86, 0.92, 1.0), 0.40) for _ in range(150)]
    s.puffs += [((0.86 + 0.04 * sin(i), 0.2 + 0.09 * i, 2.75), 0.07 + 0.02 * i, (0.8, 0.82, 0.86), 0.28 - 0.015 * i) for i in range(16)]
    s.person("clerk", stick.walk(0.2, P(mouth="teeth", hl=(-0.1, 0.35)), turn=-0.8), (2.6, 0, 0.2)); s.person("bou", stick.walk(0.5, P(mouth="o"), turn=0.8), (-2.2, 0, 0.0)); return s


@shot(13, "bund", "চার মাস, একই জায়গায়।")
def s13c(kit, t):
    s = stage(kit, ((-1.75, 1.55, 6.3), (0.10, 1.25, 0.9), 50), MOON); yogi(s, kit, t, None, 0.52); s.lamps[0] = ((0.7, 0.75, 3.1), (4.6, 2.1, 0.7), 5.5); s.lamps.append(((8.2, 2.8, 3.4), (2, 1.5, 0.8), 6)); mist(s, 26, (-14, 14, 0, 1.5, -7, -2), (1.0, 2.6), (0.42, 0.50, 0.68), 0.14); return s


# 14 to 20 ---------------------------------------------------------------------------------------------------------
def beast(s, kit, p, yaw):
    m = mat(p, yaw); s.items.append((kit["elephant"], m)); s.shades.append(((p[0], 0.02, p[2]), 1.0, 2.2, yaw, 0.75)); return m


def people(j, tn, mood="look"):
    if mood == "cheer": return P(turn=tn * 0.6, nod=0.2, hl=(-0.36, 0.54) if j % 5 else (-0.28, -0.46), hr=(0.36, 0.54) if j % 4 else (0.30, -0.44), eyes="happy" if j % 2 else "wide", mouth=("grin", "shout")[j % 2], lift=0.8)
    if mood == "hush": return P(turn=tn, eyes="wide" if j % 2 else "dot", mouth=("m", "flat", "o")[j % 3], lift=0.6, brow=0.6, hl=(-0.10, 0.08) if j % 4 == 0 else (-0.27, -0.48), hr=(0.12, 0.08) if j % 4 == 0 else (0.28, -0.47))
    return P(turn=tn, nod=0.2, eyes="wide" if j % 3 == 0 else "dot", mouth=("smile", "o", "flat", "grin")[j % 4], lift=0.4, hr=(0.34, 0.48) if j % 6 == 0 else (0.28, -0.47))


def spots(cx, cz, r0, r1, n, seed, arc=(0, 2 * pi), gap=0.72):
    g, out = R(seed), []
    for _ in range(n * 30):
        a, r = g.uniform(*arc), g.uniform(r0, r1); p = (cx + cos(a) * r, cz + sin(a) * r)
        if all((p[0] - x) ** 2 + (p[1] - z) ** 2 > gap * gap for x, z in out): out.append(p)
        if len(out) == n: break
    return out


def torches(s, kit, pts, t):
    for i, (x, z) in enumerate(pts): s.person("villager4", P(turn=-0.4 if x > 0 else 0.4, hr=(0.32, 0.40), mouth="flat"), (x, 0, z), name=f"t{i}"); flame(s, kit, hand(s.cam, "villager4", (x, 0, z), (0.32, 0.40)), t, 0.44, i + 3, lamp=(3.2, 1.45, 0.45), reach=6)


@shot(14, "bhawal", "হাতির পিঠে চড়িয়ে")
def s14(kit, t):
    s = stage(kit, ((6.6, 2.1, 4.6), (-0.95, 2.85, -6.6), 50), K.DUSK); m = beast(s, kit, (0.2, 0, -5.6), -1.02); top = (m @ (0, kit["elephant"].seat, -0.22, 1))[:3]
    s.person("sannyasi", P(y=-0.52, turn=-0.35, hl=(-0.20, -0.47), hr=(0.20, -0.47), fl=(-0.04, 0.10), fr=(0.04, 0.10), mouth="flat"), top + (0, 0.02, 0)); p = (m @ (0.95, 0, 2.7, 1))[:3]; s.person("mahut", stick.walk(0.25, P(mouth="smile", prop="lathi"), turn=-0.7), (p[0], 0, p[2]))
    ring(s, K.FOLK, [q for q in spots(0, -10.5, 0, 9, 60, 3) if q[1] < -8.4] + [(-5.6, -4.2), (-6.4, -5.4), (4.4, -4.6), (5.0, -6.0), (-6.8, -3.2)], lambda j, tn: people(j, tn), (0, -5.6), 1); torches(s, kit, ((3.5, -8.2), (-4.9, -6.6)), t); return s


STAND = P(turn=0.0, hl=(-0.27, -0.50), hr=(0.27, -0.50), mouth="flat", lids=0.08)


def meeting(s, kit, t, mood="look", near=True):
    m = beast(s, kit, (-3.7, 0, -7.6), 0.55); s.person("mahut", P(turn=0.4, prop="lathi", hr=(0.42, -0.30)), (-1.9, 0, -5.6))
    sp = [q for q in spots(0, -2.6, 3.0, 7.5, 74, 5, (pi * 0.94, pi * 2.06)) if not (q[0] < -1.7 and -9.6 < q[1] < -4.9)]
    ring(s, K.FOLK, sp, lambda j, tn: people(j, tn, mood), (0, -2.6), 2); torches(s, kit, ((2.55, -5.1), (-2.75, -4.4)), t)


@shot(15, "bhawal", "চমকে উঠলেন বোন।")
def s15a(kit, t):
    s = stage(kit, ((0.5, 1.75, 2.15), (0.12, 1.50, -2.6), 50), K.DUSK); meeting(s, kit, t, "hush"); s.person("sannyasi", replace(STAND, turn=0.55, gaze=(0.4, 0)), (-0.62, 0, -2.5)); s.person("sister", P(turn=-0.55, eyes="wide", mouth="o", lift=1, brow=0.6, hl=(-0.12, 0.10), hr=(0.13, 0.08)), (0.85, 0, -2.35)); return s


@shot(15, "bhawal", "সেই চোখ! সেই হাঁটা!")
def s15b(kit, t):
    s = stage(kit, ((0.30, 1.72, 0.25), (0.34, 1.52, -2.7), 48), K.DUSK); meeting(s, kit, t, "hush"); s.person("sannyasi", replace(STAND, turn=0.35, gaze=(0.3, 0)), (-0.18, 0, -2.85)); s.person("sister", P(turn=-0.15, eyes="wide", mouth="o", lift=1, brow=1, tear=1, hl=(-0.10, 0.05), hr=(0.12, 0.03)), (0.82, 0, -2.45)); return s


@shot(16, "bhawal", "পুরনো কাটা দাগ!")
def s16(kit, t):
    s = stage(kit, ((0.36, 0.60, -0.60), (0.36, 0.52, -2.6), 50), K.DUSK); meeting(s, kit, t, "hush"); s.person("sannyasi", replace(STAND, turn=0.1), (-0.02, 0, -2.6)); s.person("sister", P(y=-0.50, turn=-0.6, nod=-0.6, eyes="wide", mouth="o", lift=1, tear=1, gaze=(-0.8, -0.7), hl=(-0.42, -0.42), hr=(0.10, -0.20), fl=(-0.10, 0.02), fr=(0.16, 0.02)), (0.74, 0, -2.62)); return s


@shot(17, "bhawal", "আপনার দাইমার নাম কী ছিল?")
def s17(kit, t):
    s = stage(kit, ((2.1, 2.05, 2.3), (-0.05, 1.45, -2.7), 50), K.DUSK); meeting(s, kit, t, "hush"); s.person("sannyasi", replace(STAND, turn=-0.4), (0.55, 0, -3.0)); s.person("proja", P(turn=0.55, mouth="a", brow=-0.4, lift=0.4, hr=(0.46, 0.10), hl=(-0.40, -0.30)), (-0.72, 0, -2.3)); s.person("sister", P(turn=-0.4, mouth="flat", brow=0.9, hl=(-0.08, -0.05), hr=(0.10, -0.05)), (1.55, 0, -3.35)); return s


@shot(18, "bhawal", "বাইরের কারও জানার কথা না।")
def s18(kit, t):
    s = stage(kit, ((0.35, 1.85, -0.75), (0.15, 1.45, -5.6), 50), K.DUSK); sp = spots(0, -5.6, 0, 3.4, 26, 8, gap=0.78)
    ring(s, K.FOLK, [q for q in sp if q[1] < -4.3], lambda j, tn: people(j, tn, "hush"), (0.5, 0), 3); torches(s, kit, ((1.7, -6.4),), t)
    s.person("bou", P(turn=0.6, mouth="m", eyes="wide", hr=(0.24, 0.16), gaze=(1, 0), brow=0.6), (-0.62, 0, -3.75)); s.person("villager3", P(turn=-0.45, mouth="o", eyes="wide", lift=0.7, hl=(-0.12, 0.05)), (0.42, 0, -3.85)); s.person("villager5", P(turn=-0.3, mouth="flat", brow=0.8), (1.32, 0, -4.3)); return s


@shot(19, "bhawal", "অলকা।")
def s19(kit, t):
    s = stage(kit, ((0.30, 1.78, -0.35), (0.02, 1.66, -2.6), 50), K.DUSK); meeting(s, kit, t, "hush"); s.person("sannyasi", replace(STAND, turn=0.0, mouth="a", lids=0.04, lift=0.3), (0, 0, -2.6)); return s


@shot(20, "bhawal", "জয়! মেজো কুমারের জয়!")
def s20(kit, t):
    s = stage(kit, ((1.1, 2.45, 2.7), (0.0, 1.80, -3.6), 52), K.DUSK); meeting(s, kit, t, "cheer"); s.person("sannyasi", replace(STAND, turn=0.0, mouth="smile"), (0, 0, -2.9)); s.person("sister", P(turn=-0.3, eyes="happy", mouth="grin", tear=1, hl=(-0.34, 0.45), hr=(0.12, 0.05)), (0.98, 0, -2.75)); s.person("proja", P(turn=0.3, eyes="happy", mouth="grin", hl=(-0.36, 0.52), hr=(0.36, 0.52)), (-0.98, 0, -2.65))
    g = R(5); s.puffs += [((g.uniform(-2.6, 2.6), g.uniform(1.8, 4.4), g.uniform(-4.5, -1.5)), g.uniform(0.022, 0.040), ((0.96, 0.55, 0.08), (0.95, 0.72, 0.15), (0.86, 0.18, 0.16))[i % 3], 1.0) for i in range(260)]; return s


# 21 to 24 ---------------------------------------------------------------------------------------------------------
def court(s, kit, b, seen=True):
    """b is the bench that is behind the claimant."""
    who = ("judge_dhaka", "judge_kolkata", "judge_london")
    for i, w in enumerate(who):
        m = mat((0, 0, 0), i * 2 * pi / 3); p = (m @ (0, 1.32, -5.0, 1))[:3]; s.person(w, P(y=-0.12, turn=0.0, mouth="a" if i == b else "flat", brow=-0.3, hr=(0.24, -0.02) if i == b else (0.2, -0.3), hl=(-0.22, -0.28), prop="gavel" if i == b else ""), p, shadow=False)
        for q in (-1, 1): c = (m @ (q * 3.2, 0, -3.3, 1))[:3]; s.person(("lawyer", "lawyer2")[(i + (q > 0)) % 2], P(turn=-0.4 * q, mouth="flat", brow=0.2, hl=(-0.12, -0.18), hr=(0.14, -0.18)), tuple(c), name=f"l{i}{q}")


@stick.hold("gavel")
def gavel(p, x, y, P_):
    k = p.k; k.move_to(x - 0.02, y - 0.02); k.line_to(x + 0.10, y + 0.20); p.ink(0.046); k.move_to(x - 0.02, y - 0.02); k.line_to(x + 0.10, y + 0.20); p.ink(0.026, "8a5a34"); k.save(); k.translate(x + 0.115, y + 0.225); k.rotate(-0.5); k.rectangle(-0.10, -0.045, 0.20, 0.09); k.set_source_rgb(*stick._rgb("6b3f22")); k.fill_preserve(); p.ink(0.018); k.restore()


@shot(21, "court", "রাজকুমারের স্ত্রী")
def s21a(kit, t):
    s = stage(kit, ((-0.25, 1.80, 4.2), (0.05, 1.78, -1.0), 48), COURT); court(s, kit, 0); s.person("claimant", P(turn=-0.25, mouth="flat", brow=0.8), (-0.62, 0.14, 0.05)); s.person("widow", P(turn=0.70, mouth="flat", brow=-0.9, lids=0.25, hl=(-0.12, -0.12), hr=(0.12, -0.14)), (0.30, 0, 1.45)); s.lamps.append(((0.4, 2.6, 3.6), (1.5, 1.3, 1.1), 5)); return s


@shot(21, "court", "এই লোক ঠগ।")
def s21b(kit, t):
    s = stage(kit, ((0.25, 1.80, 4.1), (0.02, 1.72, -0.6), 48), COURT); court(s, kit, 0); s.person("claimant", P(turn=0.5, mouth="sad", brow=1, eyes="wide"), (0.66, 0.14, -0.05)); s.person("widow", P(turn=0.45, mouth="shout", brow=-1, lids=0.1, hr=(0.48, 0.12), hl=(-0.26, -0.40)), (-0.28, 0, 1.35)); s.lamps.append(((0.0, 2.6, 3.3), (1.5, 1.3, 1.1), 5)); return s


@shot(22, "court", "শুরু হলো মামলা।")
def s22a(kit, t):
    s = stage(kit, ((2.2, 4.9, 7.4), (-0.05, 1.75, -1.6), 54), COURT); court(s, kit, 0); s.person("claimant", P(turn=0.1, mouth="flat", brow=0.4, hl=(-0.26, -0.42), hr=(0.26, -0.42)), (0, 0.14, 0)); s.person("widow", P(turn=0.6, mouth="flat", brow=-0.8), (1.55, 0, 1.0))
    ring(s, JURY, [q for q in spots(0, 0, 2.3, 6.4, 120, 6, gap=0.64) if q[1] > -2.6 and abs(q[0]) > 1.35 - 0.05 * q[1] and q[1] < 4.0 and not (abs(q[0] - 1.55) < 0.6 and abs(q[1] - 1) < 0.9)], lambda j, tn: people(j, tn, "hush"), (0, 0), 4); s.lamps.append(((0, 4.5, 1.0), (2.2, 1.9, 1.5), 8)); return s


@shot(22, "court", "দেড় হাজার সাক্ষী!")
def s22b(kit, t):
    s = stage(kit, ((59.55, 2.65, 5.3), (60.05, 1.45, -7.0), 48), HALL); g = R(4); P_ = []
    for i in range(62): P_ += [(59.35 + 0.10 * sin(i), 2.0 - 0.92 * i), (60.45 + 0.10 * cos(i * 1.7), 1.6 - 0.92 * i), (61.5 + 0.08 * sin(i * 2.3), 1.9 - 0.92 * i)]
    for j, (x, z) in enumerate(sorted(P_, key=lambda q: q[1])): w = (JURY + K.FOLK)[int(g.integers(len(JURY + K.FOLK)))]; s.person(w, P(turn=(-0.35, 0.1, 0.35, 0.0)[j % 4], mouth=("flat", "o", "m", "smile")[j % 4], brow=0.2 * (j % 3), hr=(0.13, 0.0) if j % 5 == 0 else (0.28, -0.47)), (x, 0, z), name=f"q{j}")
    return s


def bench(kit, b, word):
    th = b * 2 * pi / 3; m = mat((0, 0, 0), th); s = stage(kit, (tuple((m @ (0.95, 1.95, 3.3, 1))[:3]), tuple((m @ (0.05, 2.02, -2.6, 1))[:3]), 52), COURT); court(s, kit, b); s.person("claimant", P(turn=0.0, nod=0.15 * b, mouth=("flat", "smile", "smile")[b], brow=0.5 - 0.3 * b, hl=(-0.27, -0.46), hr=(0.27, -0.46)), (0, 0.14, 0)); s.lamps.append((tuple((m @ (0, 3.6, -2.5, 1))[:3]), (2.0, 1.7, 1.35), 6))
    s.cards.append(Card(plate(word), tuple((m @ (0.62, 1.02, -3.72, 1))[:3]), (1.55, 0.39), 0.0, yaw=th, shadow=False, contact=0, name="plate")); return s


def plate(t):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (700, 176), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((2, 2, 697, 173), 18, fill="#3a2114"); d.rounded_rectangle((12, 12, 687, 163), 12, fill="#d8a83e"); d.rounded_rectangle((20, 20, 679, 155), 9, fill="#e9c566"); m = lettering.letters(t, 92); m.thumbnail((620, 108)); im.paste(Image.new("RGBA", m.size, "#2a1610"), (350 - m.width // 2, 88 - m.height // 2), m); return np.asarray(im).copy()


@shot(23, "court", "ঢাকা,")
def s23a(kit, t): return bench(kit, 0, "ঢাকা 1936")


@shot(23, "court", "কলকাতা,")
def s23b(kit, t): return bench(kit, 1, "কলকাতা 1940")


@shot(23, "court", "শেষে লন্ডন।")
def s23c(kit, t): return bench(kit, 2, "লন্ডন 1946")


@shot(24, "temple", "জেতার কয়েক দিনের মধ্যেই")
def s24a(kit, t):
    s = stage(kit, ((2.1, 1.75, 5.6), (0.0, 2.15, -1.5), 54), KALI); s.person("claimant", P(turn=0.15, mouth="smile", eyes="shut", hl=(-0.03, -0.12), hr=(0.05, -0.12)), (0, 0, 0.9)); s.lamps = [((0, 2.6, -3.6), (6.0, 3.2, 1.1), 7), ((0.9, 1.3, 2.4), (1.8, 1.1, 0.5), 4), ((-4.4, 3.1, 1.8), (2.6, 1.8, 0.8), 6)]
    s.person("bou2", P(turn=-0.4, eyes="shut", mouth="flat", hl=(-0.03, -0.12), hr=(0.05, -0.12)), (1.65, 0, 0.1)); s.person("villager5", P(turn=0.4, eyes="shut", mouth="flat", hl=(-0.03, -0.12), hr=(0.05, -0.12)), (-1.65, 0, -0.1)); return s


@shot(24, "temple", "এবার আর ফিরে এলেন না।")
def s24b(kit, t):
    s = stage(kit, ((0.55, 1.25, 3.3), (-0.05, 0.72, -0.9), 50), replace(KALI, sun_color=(0.42, 0.52, 0.86), exposure=1.3)); s.person("claimant", P(y=-0.50, turn=0.25, lean=0.06, roll=0.22, nod=-0.8, eyes="shut", mouth="flat", hl=(-0.26, -0.50), hr=(0.30, -0.50), fl=(-0.20, 0.0), fr=(0.24, 0.0)), (0.10, 0.12, -0.72)); s.items.append((kit["dish"], mat((-0.62, 0.02, 0.10), s=2.2)))
    s.puffs += [((-0.55 + 0.03 * sin(i * 0.9), 0.17 + 0.06 * i, 0.12), 0.028 + 0.006 * i, (0.75, 0.78, 0.88), 0.45 - 0.02 * i) for i in range(20)]; s.lamps = [((0.6, 1.9, 1.6), (0.9, 1.0, 1.5), 4), ((0, 2.6, -3.6), (1.6, 0.8, 0.3), 5)]; return s


# 25 to 27 ---------------------------------------------------------------------------------------------------------
def last(s, kit, t, k=1.0): on_pyre(s, kit); s.items.append((kit["coals"], np.eye(4))); blaze(s, t, k); smoke(s, (0.1, 1.9, -0.3), 10, 60, c=(0.20, 0.20, 0.25), a=0.22); mist(s, 14, (-24, 14, -3, 1, -44, -12), (3, 7), (0.30, 0.38, 0.56), 0.10)


@shot(25, "morning", "একটা প্রশ্ন আজও রয়ে গেছে।")
def s25(kit, t):
    s = stage(kit, ((-0.55, 1.55, 3.35), (0.0, 1.28, -0.2), 46), NIGHTFIRE); last(s, kit, t, 0.95); return s


@shot(26, "morning", "রাজকুমার যদি বেঁচেই থাকেন,")
def s26(kit, t):
    s = stage(kit, ((0.0, 1.75, 4.9), (0.0, 1.62, -0.9), 50), NIGHTFIRE); s.person("sannyasi", P(turn=0.0, mouth="flat", lids=0.05), (0.50, 0, 1.0)); s.person("prince", P(turn=0.0, mouth="flat", lids=0.12), (-0.54, 0, 1.0)); last(s, kit, t + 0.6, 1.25); s.lamps[0] = ((0, 2.3, 3.4), (2.7, 1.6, 0.85), 5); return s


@shot(27, "morning", "সেই লাশটা কার ছিল?")
def s27(kit, t):
    s = stage(kit, ((1.95, 2.05, 5.7), (-0.1, 1.95, -0.6), 50), NIGHTFIRE); last(s, kit, t + 1.1, 1.30); p = (-1.85, 0, 0.55); s.person("mashalchi", P(turn=0.6, eyes="wide", mouth="o", lift=1, hl=(-0.42, 0.12)), p); flame(s, kit, hand(s.cam, "mashalchi", p, (-0.42, 0.12)), t, 0.44, 1, lamp=(2.4, 1.2, 0.5), reach=5)
    for w, q, tn in (("satyendra", (2.05, 0, -1.0), -0.5), ("porter", (-1.75, 0, -1.7), 0.4), ("doctor", (1.35, 0, -2.1), -0.3)): s.person(w, P(turn=tn, mouth="flat", brow=0.8, eyes="wide"), q)
    return s


# ---- sets ---------------------------------------------------------------------------------------------------------
def desk_lamp(on):
    s = Shape(); s.lathe([(0.10, 0), (0.09, 0.02), (0.03, 0.05), (0.03, 0.14), (0.09, 0.18), (0.10, 0.24), (0.06, 0.29), (0.05, 0.31)], "c9962c", n=18, gloss=0.7); s.lathe([(0.05, 0.31), (0.075, 0.38), (0.06, 0.48), (0.042, 0.62), (0.040, 0.62)], "ffe3a0" if on else "8b98a6", n=18, glow=1.5 if on else 0.05, gloss=0.4); return s.done()


def small(kind):
    s = Shape()
    if kind == "plank": [s.tube([(x, 0.02, z) for x in np.linspace(-1.42, 1.42, 9)], 0.035, "8a6a3c", "wood", n=9) for z in (-0.24, 0.24)]; [s.box((x, 0.045, 0), (0.09, 0.03, 0.62), "a07c4c", "wood") for x in np.linspace(-1.0, 1.0, 11)]
    if kind == "heap":
        u, v = np.meshgrid(np.linspace(-1, 1, 46), np.linspace(-1, 1, 40), indexing="ij"); r = np.sqrt(u * u + v * v); y = 0.02 + 0.12 * np.maximum(0, 1 - r) ** 0.7 * (0.6 + 0.5 * np.abs(np.sin(u * 7 + 3 * v)) + 0.4 * np.abs(np.sin(v * 9 - u * 4))); s.grid(np.dstack([u * 0.42 + 0.04 * np.sin(v * 6), y, v * 0.40 + 0.04 * np.sin(u * 7)]), "a9a49b", "cloth", tile=1e6, flip=True)
    if kind == "seat":
        s.lathe([(0.62, 0), (0.62, 0.05), (0.001, 0.055)], "5a4424", "cloth", n=30); a = np.linspace(0, 2 * pi, 31); [s.tube(np.c_[np.cos(a) * r, np.full(31, 0.055), np.sin(a) * r], 0.02, ("6e5430", "4e3a1e")[i % 2], "cloth", n=5) for i, r in enumerate(np.arange(0.08, 0.62, 0.075))]
        for i in range(7): t = i * 0.9; s.tube([(0.86 + 0.24 * cos(t), 0.03, 0.40 + 0.24 * sin(t)), (0.86 - 0.05 * cos(t), 0.13, 0.40 - 0.05 * sin(t))], 0.030, "4a3426", "bark", n=7)
        for i in range(11): t = i * 2 * pi / 11; s.ball((0.86 + 0.34 * cos(t), 0.03, 0.40 + 0.34 * sin(t)), (0.075, 0.055, 0.065), "7d766c", n=8)
        s.lathe([(0.05, 0), (0.095, 0.05), (0.10, 0.11), (0.055, 0.17), (0.075, 0.20)], "b0752c", n=16, p=(-0.86, 0.0, 0.18), gloss=0.7); s.tube([(-0.86 + 0.09 * cos(a_), 0.20 + 0.12 * sin(a_), 0.18) for a_ in np.linspace(0, pi, 9)], 0.010, "b0752c", n=5, gloss=0.6)
        s.tube([(-0.98, 0, -0.30), (-1.0, 1.50, -0.30)], 0.020, "6d655e", "tin", n=8, gloss=0.4); s.tube([(-1.0, 1.45, -0.30), (-1.0, 1.95, -0.30)], (0.018, 0.004), "8f8880", "tin", n=7, gloss=0.5)
        for q in (-1, 1): s.tube([(-1.0, 1.50, -0.30), (-1.0 + 0.11 * q, 1.55, -0.30), (-1.0 + 0.145 * q, 1.68, -0.30), (-1.0 + 0.10 * q, 1.88, -0.30)], (0.018, 0.017, 0.015, 0.004), "8f8880", "tin", n=7, gloss=0.5)
    return s.done()


def load(place):
    src = HERE; w = lambda n, f, m, c, r, p: Set(keep("bhawal-" + n, f, *src), m, centre=c, radius=r, probe=p); base = dict(place=place, torch=T.torch(), bier=L.empty_bier())
    if place in ("darjeeling", "bhawal"): return {**K.load(place), "white": L.body(), "ochre": L.body("93612e", "4a3826", False, 2), "plank": small("plank"), "heap": small("heap")}
    if place == "morning":
        d = Shape(); L.lampdish(d, (0, 0, 0)); return {**base, "world": w("morning", L.new_ground, DAWN, (0, 2, -2), 26.0, (0, 2.5, 3.5)), "ochre": L.body("93612e", "4a3826", False, 2), "coals": coals(), "dish2": d.done()}
    if place == "rail": return {**base, "world": w("rail", L.rail, DAY, (0, 2, -2), 24.0, (0, 2.5, 3)), "train": L.train()}
    if place == "room": return {**base, "world": w("room", L.room, ROOM, (0, 1.5, 0), 6.0, (0.3, 1.5, 0.6)), "blanket": L.body("6d2f38", "", False, 3, True), "white": L.body("e2ddd0", "", False, 1), "lamp": (desk_lamp(True), desk_lamp(False))}
    if place == "bund": return {**base, "world": w("bund", L.bund, WINTER, (0, 2, 0), 34.0, (0, 1.5, 6)), "boat": L.boat(), "seat": small("seat")}
    if place == "court": return {**base, "world": w("court", L.courts, COURT, (30, 2, -20), 62.0, (0, 2.2, 1.5))}
    d = Shape(); L.lampdish(d, (0, 0, 0), False); return {**base, "world": w("temple", L.temple, KALI, (0, 3, -2), 24.0, (0, 1.8, 2)), "dish": d.done()}


if __name__ == "__main__":
    import time
    from PIL import Image
    from stickman.render import ClipRenderer
    W, H, out, want = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]; out.mkdir(exist_ok=True); Rr = ClipRenderer(W, H, scale=1.6 if W > 400 else 1.3); todo = [x for x in SHOTS if want == "all" or x[2] in want.split(",") or x[0] in want.split(",")]
    for place in dict.fromkeys(x[2] for x in todo):
        a = time.time(); kit = load(place); print(place, "loaded", round(time.time() - a, 1), len(kit["world"].solid.f), flush=True)
        for name, line, pl, word, t, f in todo:
            if pl != place: continue
            a = time.time(); s = f(kit, t); F = s.frame([(-1, word)], 1e9, lens=0.08, low=0.80); F.lamps = s.lamps[:4]; r = Rr.frame(F, kit["world"]); Image.frombytes("RGB", (W, H), bytes(r)).save(out / f"{name}.png"); print(name, round(time.time() - a, 1), flush=True)
