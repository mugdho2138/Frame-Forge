# Sable

The main character of the YouTube channel **Breakwit**. The channel banner and logo are in `images/logo/`.

**Read `guide.md` first.** It holds the rules for every video.

The channel's one character, drawn from a real skeleton. Colour: bone white, black line, red scarf.

| file | what it is |
|---|---|
| `face.py` | 49 eye expressions. Everything he feels is in eyes and brows; the mouth appears only while he speaks |
| `bones.py` | real bone lengths, joint limits (elbow, knee, wrist, neck) and a balance check |
| `poses.py` | 66 poses for that skeleton |
| `real.py` | moves him with recordings of real people (`cinema/moves`) |
| `sable.py` | the drawing |
| `motion.py`, `moves/` | reusable moves from real human recordings |
| `people.py`, `props.py` | background people and common props |
| `images/`, `clips/` | all sheets and test videos |
| `art.py` | rounds and lights his drawing for finished pictures |
| `world3d.py`, `brand.py` | the Breakwit banner and logo in a real 3D prison (see `guide.md`) |
| `scenes.py` | three places: train platform, forest camp, cabin |

    python -m stickman.sable.sheet faces     # images/faces.png
    python -m stickman.sable.sheet poses     # images/poses_*.png
    python -m stickman.sable.sheet moves     # images/moves.png
    python -m stickman.sable.scenes          # the three places

## Moves (motion.py)

Real motion-capture moves on Sable. `Move("walk").svg(t)` gives the drawing at time t; `travelled(t)` gives how far he has gone.
Test videos: `python3 -m stickman.sable.motion OUTDIR`. "dig" exists but is not good enough to use yet.

## Background people and props

- `people.py`: `person(seed)` or `Person(kind=..., wear=..., hat=...)`; `.svg(J)` takes joints from `Move.joints(t)`, so library moves work.
- `props.py`: 54 props; `place(name, x, y)` puts one into a scene at its real size.
