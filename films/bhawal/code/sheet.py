import sys
sys.path[:0] = [str(__import__("pathlib").Path(__file__).resolve().parents[i]) for i in (3, 0)]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from stickman import stick, lettering
from stickman.stick import Pose
import cast

W = 1800
rng = np.random.default_rng(2)
S = 330
P0 = lambda **k: Pose(**{**dict(turn=0.18), **k})
ROWS = [
    (720, "p", [
        ("prince", "রাজকুমার রমেন্দ্রনারায়ণ", "1909, দার্জিলিং যাওয়ার আগে", P0(mouth="smile"), P0(turn=-0.3, mouth="sad", brow=0.9, lids=0.42)),
        ("sannyasi", "সন্ন্যাসী", "1921, গায়ে ছাই, মাথায় জটা", P0(turn=0.1), P0(turn=0.0, lids=0.02, gaze=(0, 0.1))),
        ("claimant", "মামলার বাদী", "1930-46, আদালতে", P0(turn=0.25), P0(turn=0.45, mouth="a", lift=0.5)),
    ]),
    (640, "p", [
        ("sister", "বোন জ্যোতির্ময়ী", "1921, ভাইকে চিনতে পারেন", P0(turn=-0.2, mouth="smile"), P0(turn=0.2, eyes="wide", mouth="o", lift=1, tear=0.6)),
        ("wife", "স্ত্রী বিভাবতী", "1909, সধবা সাজ", P0(turn=0.15, mouth="smile"), P0(turn=0.2, mouth="sad", brow=0.9)),
        ("widow", "স্ত্রী বিভাবতী", "1921-46, বিধবার সাদা থান", P0(turn=-0.3), P0(turn=-0.75, mouth="flat", brow=-0.9, lids=0.3)),
    ]),
    (560, "s", [
        ("satyendra", "সত্যেন্দ্রনাথ", "স্ত্রীর বড় ভাই", P0(prop="telegram", hr=(0.40, -0.36)), None),
        ("doctor", "ডাক্তার আশুতোষ", "পারিবারিক চিকিৎসক", P0(prop="doctor_bag", hr=(0.33, -0.44), brow=0.6), None),
        ("mashalchi", "মশালধারী", "শ্মশানের প্রথম মুখ", P0(prop="mashal", hr=(0.44, -0.10), eyes="wide", mouth="o", lift=0.7), None),
        ("porter", "পাহাড়ি বাহক", "খাটিয়া কাঁধে নেয়", P0(prop="lantern", hr=(0.38, -0.06)), None),
        ("mahut", "মাহুত", "হাতি চালায়", P0(prop="lathi", hr=(0.44, -0.34), mouth="smile"), None),
    ]),
    (560, "s", [
        ("proja", "বুড়ো প্রজা", "দাইমার নাম জিজ্ঞেস করে", P0(prop="lathi", hr=(0.44, -0.34), mouth="a", brow=-0.3), None),
        ("villager", "গ্রামের মানুষ", "ভিড়: \"জয়!\"", P0(hl=(-0.36, 0.53), hr=(0.36, 0.53), mouth="shout", eyes="happy"), None),
        ("judge_dhaka", "ঢাকার বিচারক", "1936, গাউন", P0(), None),
        ("judge_kolkata", "কলকাতার বিচারক", "1940, গাউন ও উইগ", P0(turn=-0.15), None),
        ("judge_london", "লন্ডনের বিচারক", "1946, সাধারণ স্যুট", P0(), None),
    ]),
]
HEAD = 170
H = HEAD + sum(r[0] for r in ROWS) + 40
paper = np.ones((H, W, 3)) * (238, 227, 203)
n = np.asarray(Image.fromarray(rng.integers(0, 255, (H // 60 + 2, W // 60 + 2), "u1")).resize((W, H), Image.BICUBIC)).astype(float) / 255 - 0.5
paper += n[..., None] * (9, 11, 15) + rng.normal(0, 1.6, (H, W, 1))
im = Image.fromarray(np.clip(paper, 0, 255).astype("u1")); d = ImageDraw.Draw(im, "RGBA")


def over(a, at):
    f = Image.fromarray(a).convert("RGBA") if a.shape[2] == 4 else a
    q = np.asarray(f).astype(float); al = q[..., 3:] / 255
    rgb = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-6), 0).clip(0, 255)
    im.paste(Image.fromarray(rgb.astype("u1")), at, Image.fromarray((al[..., 0] * 255).astype("u1")))


def text(t, size, cx, y, c="2a1c1a"):
    a = lettering._paint(t, size, False, 2, lambda k: (k.set_source_rgba(1, 1, 1, 1), k.fill()))[:, :, 3]
    m = Image.fromarray(np.ascontiguousarray(a)); b = m.getbbox(); m = m.crop((b[0], 0, b[2], m.height))
    im.paste(Image.new("RGB", m.size, "#" + c), (int(cx - m.width / 2), int(y - size * 0.45)), m)


text("ভাওয়ালের মৃত রাজকুমার", 74, W / 2, 40, "7c1f35")
y = HEAD
for (h, kind, row), tall in zip(ROWS, (2.10, 1.72, 1.98, 1.98)):
    w = (W - 60) / len(row)
    d.line((60, y - 8, W - 60, y - 8), fill=(120, 95, 70, 110), width=2)
    for i, (who, name, role, pose, act) in enumerate(row):
        cx = 30 + w * (i + 0.5)
        px = int((h - 158) * 2.7 / tall)
        a = stick.draw(stick.CAST[who], pose, px)
        foot = y + h - 128
        fx = cx - (128 if act else 0)
        e = Image.new("L", (int(px * 0.34), int(px * 0.05)), 0); ImageDraw.Draw(e).ellipse((6, 4, e.width - 6, e.height - 4), fill=95); e = e.filter(ImageFilter.GaussianBlur(5))
        im.paste(Image.new("RGB", e.size, "#5a4636"), (int(fx - e.width / 2), int(foot - e.height / 2)), e)
        over(a, (int(fx - a.shape[1] / 2), int(foot - px + px * stick.FOOT / 2.7)))
        if act:  # the face that matters in the film
            R = 128
            big = stick.draw(stick.CAST[who], act, 1150)
            sz = stick.CAST[who].size
            hy = int(1150 - (stick.FOOT + (stick.HIP + stick.TORSO + 0.17) * sz) / 2.7 * 1150)
            r = 190
            c = big[max(0, hy - r):hy + r, big.shape[1] // 2 - r:big.shape[1] // 2 + r]
            q = c.astype(float); bg = np.array((196, 205, 190) if "wi" in who or who == "sister" else (190, 172, 146), float)
            f = Image.fromarray((q[..., :3] + bg * (1 - q[..., 3:] / 255)).clip(0, 255).astype("u1")).resize((R * 2, R * 2), Image.LANCZOS)
            m = Image.new("L", (R * 8, R * 8), 0); ImageDraw.Draw(m).ellipse((8, 8, R * 8 - 8, R * 8 - 8), fill=255); m = m.resize((R * 2, R * 2), Image.LANCZOS)
            bx, by = int(cx + 18), y + 120
            o = Image.new("L", (R * 8 + 48, R * 8 + 48), 0); ImageDraw.Draw(o).ellipse((0, 0, R * 8 + 47, R * 8 + 47), fill=255); o = o.resize((R * 2 + 12, R * 2 + 12), Image.LANCZOS)
            im.paste(Image.new("RGB", o.size, "#2a1c1a"), (bx - 6, by - 6), o); im.paste(f, (bx, by), m)
            if who == "sannyasi":  # the scar his sister knows
                z = stick.draw(stick.CAST[who], pose, 3600); q0 = 3600 / 2.7
                X, Y = int(z.shape[1] / 2 + 0.105 * q0), int(3600 - (stick.FOOT + 0.10) * q0); r = 165
                q = z[Y - r:Y + r, X - r:X + r].astype(float)
                f = Image.fromarray((q[..., :3] + np.array((190, 172, 146.0)) * (1 - q[..., 3:] / 255)).clip(0, 255).astype("u1")).resize((150, 150), Image.LANCZOS)
                m = Image.new("L", (600, 600), 0); ImageDraw.Draw(m).ellipse((6, 6, 594, 594), fill=255); m = m.resize((150, 150), Image.LANCZOS)
                o = m.resize((162, 162)); bx, by = int(cx + 70), y + 400
                im.paste(Image.new("RGB", o.size, "#2a1c1a"), (bx - 6, by - 6), o); im.paste(f, (bx, by), m); text("পায়ের দাগ", 24, cx + 145, y + 558, "8a2620")
        text(name, 40 if act else 34, cx, y + h - 98)
        text(role, 27 if act else 24, cx, y + h - 48, "6b5544")
    y += h
im.save("cast_sheet.png")
