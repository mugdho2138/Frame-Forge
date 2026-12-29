"""Plan + place + people -> film. The graphics chip draws, the other cores draw the people for the coming frames, ffmpeg writes at the same time."""
import os
import subprocess
import time

import numpy as np

from .people import seen

SHUTTER = .55                     # of a frame


def passes(speed, fps, h, few=4, most=8):
    """More pictures inside one frame the faster it goes."""
    return int(np.clip(np.ceil(speed / fps * SHUTTER * h / 11), few, most))


def caption(text, w, h, font, y=.775):
    from PIL import Image, ImageDraw, ImageFont
    size = int(w * .064)
    f = ImageFont.truetype(font, size)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    rows, row = [], ""
    for q in text.split():
        if row and d.textlength(row + " " + q, font=f) > w * .84:
            rows.append(row)
            row = q
        else:
            row = (row + " " + q).strip()
    rows.append(row)
    if len(rows) == 2:                                            # two rows of about the same length, never one word alone
        q = text.split()
        rows = min(([" ".join(q[:i]), " ".join(q[i:])] for i in range(1, len(q))), key=lambda r: max(d.textlength(x, font=f) for x in r))
    for i, r in enumerate(rows):
        d.text((w / 2, h * y + (i - (len(rows) - 1) / 2) * size * 1.18), r, font=f, fill="white", anchor="mm", stroke_width=int(w * .0085), stroke_fill=(8, 8, 10, 255))
    a = np.asarray(im, np.float32)
    ys = np.nonzero(a[..., 3].any(1))[0]
    return ys[0], ys[-1] + 1, a[ys[0]:ys[-1] + 1, :, :3], a[ys[0]:ys[-1] + 1, :, 3:] / 255


class Recorder:
    def __init__(self, view, lit, plan, folk, cast, look=None, words=(), font=None, fps=30):
        """cast(t) -> list of people.Shown; look(t) -> more of what View.frame takes (expo, weights ...); words: [(from, to, text)]"""
        self.view, self.lit, self.plan, self.folk, self.cast, self.fps = view, lit, plan, folk, cast, fps
        self.look = look or (lambda t: {})
        self.words = [(a, b, caption(s, view.w, view.h, font)) for a, b, s in words]
        self.last = None
        self.spent = dict(people=0.0, picture=0.0, write=0.0)

    def scale(self, t, shown):
        """Dots per drawing unit each one needs now for his own distance, in steps so that textures are used again."""
        E = np.array(self.plan.at(t)[0])
        ky = self.plan.ky(self.plan.at(t)[2])
        return [np.ceil(self.view.h * ky / 2 / np.linalg.norm(np.subtract(s.at, E) + (0, 0, 1)) / 303 * 1.15 * 4) / 4 for s in shown]

    def ask(self, t):
        shown = self.cast(t)
        return self.folk.ask(shown, self.scale(t, shown), [seen(self.plan, t, s) for s in shown]) if shown else []

    def frame(self, t, asked=None):
        a = time.time()
        cards = self.folk.cards(self.view.ctx, self.ask(t) if asked is None else asked)
        b = time.time()
        dt = SHUTTER / self.fps
        n, j = passes(self.plan.speed(t), self.fps, self.view.h), int(round(t * self.fps))
        follows, self.last = self.last == j - 1, j
        if not follows:                                               # nothing to go on from: look twice as long
            n = max(8, n)
        T = t + ((np.arange(n) + .5) / n - .5) * dt
        g = dt / n / 2
        cam = lambda x: self.plan.at(min(max(x, 0), self.plan.end))
        smear = [(cam(x - g), cam(x + g)) for x in T]
        k = dict(seed=j, follows=follows)
        k.update(self.look(t))
        im = np.array(self.view.frame(self.lit, [cam(x) for x in T], smear=smear, people=cards, **k))
        self.spent["people"] += b - a
        self.spent["picture"] += time.time() - b
        for p, q, (y0, y1, c, al) in self.words:
            u = min((t - p) / .07, (q - t) / .07, 1)
            if u > 0:
                im = im.copy() if not im.flags.writeable else im
                im[y0:y1] = im[y0:y1] * (1 - al * u) + c * al * u + .5
        return im

    def film(self, path, start=0.0, end=None, ahead=8, codec=("-c:v", "libx264", "-preset", "veryfast", "-crf", "16"), say=print):
        N = range(int(round(start * self.fps)), int(round((end or self.plan.end) * self.fps)))
        size = f"{self.view.w}x{self.view.h}"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", str(self.fps), "-i", "-", *codec, "-vf",
                               "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                               "-movflags", "+faststart", os.fspath(path)], stdin=subprocess.PIPE)
        t0, line = time.time(), {}
        for j, i in enumerate(N):
            for q in range(i, min(i + ahead, N.stop)):
                if q not in line:
                    line[q] = self.ask(q / self.fps)
            im = self.frame(i / self.fps, line.pop(i))
            a = time.time()
            ff.stdin.write(im.tobytes())
            self.spent["write"] += time.time() - a
            if say and j % 60 == 59:
                say(f"{j + 1}/{len(N)}  {(time.time() - t0) / (j + 1):.2f} s a frame", flush=True)
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("ffmpeg could not write " + os.fspath(path))
        return time.time() - t0
