"""World-distance walking with fixed footfall anchors, including a short last step."""

from dataclasses import dataclass
from frameforge.core.engine import E, sin, cos, pi, sat, ease


@dataclass(frozen=True)
class Walk:
    time: float
    steps: int = 6
    period: float = 0.46
    length: float = 0.76

    @property
    def phase(self):
        return min(self.steps, max(0.0, self.time / self.period))

    @property
    def travel(self):
        u = self.phase
        # Midpoint of successive support feet. Ease in and settle on the last anchor.
        if u < 1:
            return (u * u * 0.5 - (self.steps - 1)) * self.length
        v = self.steps - u
        return -(0.5 * v * v if v < 1 else v - 0.5) * self.length

    @property
    def weight(self):
        return E(self.phase, 0, 0.65) * (
            1 - E(self.phase, self.steps - 0.75, self.steps)
        )

    def leg(self, k):
        u = self.phase
        step = min(int(u), self.steps - 1)
        if (step % 2 == 0) != (k == 1):
            step -= 1
        v = sat((u - step - 0.055) / 0.89)

        def anchor(i):
            return max(0, min(i + 1, self.steps - 1)) * self.length

        z = (
            anchor(step - 2) * (1 - ease(v))
            + anchor(step) * ease(v)
            - (self.steps - 1) * self.length
            - self.travel
        )
        lift = sin(pi * v) ** 2
        return z + k * 0.057, 0.218 * lift, 0.31 * sin(2 * pi * v) * lift

    def torso(self):
        angle = self.phase * pi
        w = self.weight
        return (
            -0.064 * cos(angle * 2 - 0.95) * w,
            0.025 + 0.055 * w,
            -0.069 * sin(angle) * w,
            0.105 * cos(angle - 0.28) * w,
        )
