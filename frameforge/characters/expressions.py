"""Reusable acting poses for the upper body. Render the contact sheet."""

from frameforge.core.engine import *
from frameforge.characters.actor import boy
from frameforge.environment.workshop import room
from pathlib import Path
import subprocess as sp

# eyes, brow slope, mouth curve, gap, width, tilt, pupil x, pupil y, asymmetry
poses = {
    "Curious": (0.97, -0.06, 0.016, 0.015, 0.183, -0.17, 0.69, 0.34, 0.046),
    "Determined": (0.84, 0.23, 0.002, 0.003, 0.22, 0.035, 0, 0, 0.002),
    "Concerned": (0.89, -0.23, -0.041, 0.012, 0.19, 0.09, 0.53, -0.83, -0.018),
    "Surprised": (1.31, -0.045, 0.004, 0.112, 0.108, -0.06, 0.04, 0.39, 0.011),
    "Doubtful": (0.63, 0.013, -0.012, 0.008, 0.20, 0.102, -0.77, 0, 0.054),
    "Amused": (0.865, 0.13, 0.063, 0.049, 0.285, 0.135, -0.72, 0.02, 0.015),
    "Winking": (1.0, -0.04, 0.049, 0.017, 0.242, -0.109, 0.46, 0.11, 0.04),
    "Delighted": (0.023, 0.02, 0.071, 0.119, 0.352, -0.123, 0, 0, 0),
    "Furious": (0.79, 0.34, -0.05, 0.058, 0.252, 0.018, -0.18, 0, 0.009),
    "Afraid": (1.17, -0.236, -0.041, 0.114, 0.223, 0.079, 0.82, -0.2, 0.008),
    "Relieved": (0.045, -0.182, 0.038, 0.021, 0.231, 0.051, 0.28, 0, 0),
    "Proud": (0.923, 0.068, 0.062, 0.082, 0.308, 0.057, 0.11, 0.04, 0.011),
}


def preset(tag):
    eyes, angle, smile, gap, width, roll, gx, gy, asym = poses[tag]
    return dict(
        eyes=eyes,
        angle=angle,
        smile=smile,
        gap=gap,
        width=width,
        roll=roll,
        gx=gx,
        gy=gy,
        asym=asym,
        wink=0 if tag == "Winking" else 1,
        brow=0.022,
        pitch=0.066,
        yaw=gx * 0.23,
        hand=V(0.03, 0.112, 0.863),
    )


if __name__ == "__main__":
    r = Renderer(576, 576)
    Path("proofs").mkdir(exist_ok=True)
    args = []
    for i, tag in enumerate(poses):
        s = Stage()
        s.amb = 1.12
        room(s, 1)
        boy(s, 1, preset(tag))
        s.cam = (V(-0.33, 1.49, 3.35), V(-0.33, 1.346, 0), 36)
        s.lamp((0.74, 2.38, -0.49), "70caff", 1.72)
        s.lamp((0.44, 1.5, 1.97), "ffd2a0", 0.802)
        path = f"proofs/{tag}.png"
        Image.frombytes("RGB", (576, 576), r.frame(s)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        ).save(path)
        args += ["-label", f"{i+1:02}   {tag}", path]
    sp.run(
        [
            "montage",
            "-font",
            "DejaVu-Sans-Bold",
            "-fill",
            "#FCECC9",
            "-pointsize",
            "26",
            "-background",
            "#101727",
            *args,
            "-tile",
            "3x4",
            "-geometry",
            "480x480+8+14",
            "-quality",
            "95",
            "../Acting-Sheet.jpg",
        ],
        check=True,
    )
