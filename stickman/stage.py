"""Short names for what every film does: put people in the picture, hold drawings on twelves, show the spoken words."""
from dataclasses import dataclass, field
from math import pi
import numpy as np
from stickman import stick, extras  # extras registers the drawings characters can wear
from stickman.lettering import caption
from stickman.render import Card, Frame, seen


@dataclass
class Stage:
    cam: tuple  # eye, target, lens
    t: float
    items: list = field(default_factory=list)
    cards: list = field(default_factory=list)
    shades: list = field(default_factory=list)
    puffs: list = field(default_factory=list)

    @property
    def h(self):
        """Drawing time: characters change twelve times a second, the camera every frame."""
        return float(np.floor(self.t * 12 + 1e-6) / 12)

    def person(self, who, pose, at, **kw):
        """who is a name in CAST. at is the ground under the feet. People outside the picture cost nothing."""
        if not seen(self.cam, np.add(at, (0, 1, 0)), 1.9):
            return
        d = max(1.0, np.linalg.norm(np.asarray(at) - self.cam[0]))
        px = int(np.clip(2.7 / d * 1920 / (2 * np.tan(np.radians(self.cam[2]) / 2)) * 0.72, 160, 1400)) // 100 * 100 + 60
        h = self.h if d < 7 else np.floor(self.h * 6) / 6
        self.cards.append(Card(stick.draw(stick.CAST[who], stick.alive(pose, h, len(who)), px), at, (stick.WIDE, stick.TALL), stick.FOOT, **kw))

    def drive(self, vehicle, at, yaw=0.0, travel=0.0, **kw):
        self.items += vehicle.items(at, yaw, travel, **kw)
        self.shades.append(vehicle.shade(at, yaw))

    def frame(self, words=(), end=1e9, lens=0.22, low=0.700, accent="ffd94a"):
        """The finished Frame. words is [(second, text), ...]; each stays until the next one starts."""
        F = Frame(self.cam, self.items, self.cards, self.puffs, self.shades, lens=lens, focus=float(np.linalg.norm(np.subtract(self.cam[1], self.cam[0]))))
        w = next((w for (a, w), b in zip(words, [x[0] for x in words[1:]] + [end]) if a <= self.t < b), "")
        if w:
            pic = caption(w, accent if w[-1] in "!\"" else "ffffff")
            F.overlay = (pic, low, min(0.80, pic.shape[1] / 1500))
        return F


def talk(t, spans):
    """Lip shapes on threes inside the speaking spans [(from, to), ...], otherwise None."""
    return ("a", "e", "o", "teeth", "a", "m")[int(t * 10) % 6] if any(a <= t < b for a, b in spans) else None
