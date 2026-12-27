"""Contact sheets:  python -m stickman.sable.sheet faces|poses [names]"""
import sys
from pathlib import Path
import numpy as np, cv2
from stickman.sable import sable, face
from stickman.sable.bones import Pose, solve

OUT = Path(__file__).resolve().parent / "images"


def tile(svg_text, box, w, h):
    x, y, bw, bh = box
    s = svg_text.replace(f'width="{sable.W*sable.PX:.0f}" height="{sable.H*sable.PX:.0f}" viewBox="{-sable.W/2} {-sable.BASE} {sable.W} {sable.H}"', f'width="{w}" height="{h}" viewBox="{x} {y} {bw} {bh}"')
    im = sable.raster(s); a = im[..., 3:]
    return ((im[..., :3] * a + np.array((.93, .925, .91)) * (1 - a)) * 255).astype(np.uint8)[..., ::-1].copy()


def grid(tiles, cols, title):
    h, w = tiles[0][1].shape[:2]; rows = (len(tiles) + cols - 1) // cols
    S = np.full((70 + rows * (h + 34), cols * w, 3), (232, 236, 237), np.uint8)
    cv2.putText(S, title, (20, 46), cv2.FONT_HERSHEY_DUPLEX, 1.1, (30, 28, 30), 2, cv2.LINE_AA)
    for i, (n, t) in enumerate(tiles):
        r, c = divmod(i, cols); y = 70 + r * (h + 34); x = c * w; S[y:y + h, x:x + w] = t
        (tw, _), _ = cv2.getTextSize(n, cv2.FONT_HERSHEY_DUPLEX, .6, 1); cv2.putText(S, n, (x + (w - tw) // 2, y + h + 22), cv2.FONT_HERSHEY_DUPLEX, .6, (40, 36, 40), 1, cv2.LINE_AA)
    return S


def faces(names):
    J, _ = solve(Pose()); top = -J["head"][1] * sable.UNITS
    return grid([(n.replace("_", " "), tile(sable.svg(Pose(face=n)), (-62, top - 58, 124, 124), 230, 230)) for n in names], 7, "Sable - eyes")


def strips(clips=("walk", "run", "sit_stand", "stumble"), n=8):
    """Eight moments of each recording, so that the movement can be judged."""
    import numpy as np, cv2
    from stickman.sable import real, poses
    rows = []
    for name in clips:
        total = real.frames(name)
        span = min(total, 34) if name in ("walk", "run") else total
        for i in np.linspace(0, span - 1, n).astype(int):
            J = real.joints(name, int(i))
            P_ = Pose(view=72, face="calm" if name in ("walk", "sit_stand") else "determined" if name == "run" else "shocked")
            s = sable.svg(P_, J)
            x = J["hips"][2] * sable.UNITS * np.sin(np.radians(72))
            rows.append((f"{name.replace('_', ' ')} {len(rows) % n + 1}", tile(s, (x - 220, -600, 440, 640), 198, 288)))
    return grid(rows, n, "Sable - moved by real human recordings")


if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    OUT.mkdir(exist_ok=True)
    if what == "faces": cv2.imwrite(str(OUT / "faces.png"), faces(names or list(face.E)))
    elif what == "moves": cv2.imwrite(str(OUT / "moves.png"), strips())
    else:
        from stickman.sable import poses
        poses.sheet(names)
