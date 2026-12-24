# Cinema: the upgraded stickman people

`stickman/` has two kinds of people. Choose one for each film; both stay.

| | Classic (`stickman/stick.py`) | Cinema (`stickman/cinema/`) |
| --- | --- | --- |
| Made for | Quick Shorts, the first Inko Clips films | Long films, short-film look |
| Limbs | Ink lines that bend like noodles | Upper arm, forearm, thigh and shin of fixed length, with joints |
| Movement | Poses and a drawn walk | Recordings of real people (motion capture) |
| Light | Painted shading | Every layer is lit: torch, stove, fog night, dawn |
| Clothes | Flat colours | Knit, checks, folds, fringes; bags and hems swing |
| Seen from | Front to side | Front to side, and from behind |

## Use it

```python
from stickman.cinema import rig, motion
from stickman.cinema.rig import Act, Who, Look

rig.PEOPLE["rafi"] = Who(Look(name="rafi", skin="d79c6c", low="none", scarf=""), top="3e6b58",
                         legs="4a4f5c", feet="shoe", hair="sajib", neck="knit")
people, travel = motion.play("walk", view=24)          # one Skel for each frame at 30 a second, and the metres walked
picture = rig.draw_skel("rafi", people[40], Act(mouth="smile"), 1000)          # premultiplied RGBA
still = rig.draw("rafi", Act(turn=.4, **rig.REST), 1000)                       # a pose without a recording
```

Move the picture by `travel[i]` times the size of the person. A standing foot is nailed to its spot, so nothing slides.

| Clip | What it is |
| --- | --- |
| `walk`, `happy`, `tired`, `old` | Walking: normal, cheerful, worn out, aged |
| `walk_scared`, `search`, `look` | Afraid; bending down to search; looking around |
| `start_run`, `run_fast`, `run` | Starting to run; running; running and stopping short |
| `stumble`, `cold`, `sit` | Stumbling; freezing; sitting down and getting up |

`motion.aim(skel, degrees)` lets the near hand hold a torch forward. `upright` in `play` straightens a bent back.
Light is a `rig.Light`. A film with its own cast: `films/kanabhula/code/cast.py`. A small film to judge movement: `move_test.py` beside it.

More clips: save a BVH file from the CMU library with `motion.read_bvh(path)` as `moves/name.npy` (millimetres, int16).

## Not done yet

The people are not yet placed in the renderer of `stickman/render.py`; the tests use the painted ground in `plates.py`.

## Thanks

Movement data: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, created with funding from NSF EIA-0196217;
BVH conversion by Bruce Hahne. Free for films and products, but the recordings themselves must not be resold.

## Places
`world.py` draws real-looking places (fog that catches light, up to four lamps with shadows, water with reflections, people standing in the grass), `nature.py` makes what stands in them: stubble, grass, date palms, trees, bamboo, banana, straw stacks, boats, water hyacinth. Example: `films/kanabhula/code/places.py` (`python places.py road field yard scare beel`, `--small` for a quick look).
