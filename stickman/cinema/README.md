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

## Fast preview
`python -m stickman.cinema.preview film1 out.mp4 --sound DIR/sound.wav` (inside `films/<film>/code`) draws the whole film with its real timeline, cameras, people, lips and captions, but without light. `... film1 view` opens it in a browser to play and drag. Never judge movement with a full render.

## Movement: recordings of people only
The owner looked at both and decided: walks and runs stay as they were (`body.stroll`, `body.jog`, `body.flee`, `motion.play`). He turned down the calculated ones: do not use `gait.go`, nor `Performer.turn`, `walk_to`, `sit` and `stand`. They pass every measurement and still do not look like a person.
What a body does with its weight comes from a recording: `sit_stand` (sits down on a low stool, rests, gets up), `turn_back` (walks, turns round, walks back), `stairs_up` (three steps). For somebody who turns, give `play()` a fixed `right=(x, y, z)`: the way the screen goes in the recording. More: the CMU index lists 2500 recordings by what they show; `motion.read_bvh`.
`qa.py` finds faults; it does not tell whether a movement is good. Show the owner a short clip.

## Acting and things
`perform.Performer` reaches, holds and lets go; `perform.turned()` takes a handle from the door that is drawn, so hand and handle cannot part. `perform.nearer()` keeps somebody on a chair or stair from being cut by it.
`faces.Face("calm", seed=3).to(1, "surprise").to(2, "worry", .8).look(.9, .7)` glides between moods; lips move only when `lips=` is given. Every movement is first a clip in the manner of `suite.py`: `python -m stickman.cinema.suite check`, then `python -m stickman.cinema.preview stickman.cinema.suite out.mp4 --fps 30`. Look at it: numbers do not see a door that opens the wrong way.

## The finished film
`python -m stickman.cinema.produce film1 WORKDIR out.mp4 --sound WORKDIR/sound.wav` (on Kaggle: `bash stickman/cinema/kaggle.sh films/kanabhula/code film1 1920x1080 30`). Start the same command again after any stop. Only changed pictures are drawn again; new captions or voices draw none. WORKDIR/manifest.json holds the state. RENDERED appears only when size, rate, number of frames and sound are right.

## Speed
`compose.c` lights the people about 40 times faster than the Python sums (within 1 of 255 levels). It needs `gcc`; without it, or with `FRAMEFORGE_COMPOSE=old`, the old sums run. `films/kanabhula/code/bench120.py` times 120 fixed hard frames from launch to a checked MP4.
