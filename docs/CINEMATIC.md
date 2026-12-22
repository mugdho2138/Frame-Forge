# Cinematic render path

An optional photographic path for real-world objects next to voxel characters. It runs on the same OpenGL context, with or without a GPU. Films that use a plain `Stage` never enter it.

```python
from frameforge.core.cinematic import Film
from frameforge.core.engine import V, T
from frameforge.characters import dog
from frameforge.environment import homestead as hs

def scene(t):
    s = Film()                       # a Stage; world units are metres
    s.t = t
    s.cam = (V(-3, .7, 41.5), V(0, .9, 40.2), 50, 3.1)   # eye, target, lens, focus distance
    s.aperture = .005                # lens blur; use .001 for wide shots
    s.shadow = (V(0, .4, 40), 3.2)   # centre and radius of the sun shadow window
    hs.setting(s); hs.meadow(s, s.cam[0])
    pose, phase = dog.gallop(6.6 * t)          # distance drives the gait, so planted paws stay planted
    bones, *_ = dog.pose(**pose)
    dog.draw(s, T(0, 0, 40 + 6.6 * t), bones, jaw=.3)
    s.rules = dict(anchor=V(0, 0, 40 + 6.6 * t))  # tracking shot: camera speed is relative to the subject
    return s
```

Set `s.sky` to `DAY` (default), `SUNSET` or `NIGHT` from `core/cinematic.py` for time of day, then match `s.sun` and `s.sun_color` to it.

| Module | Contents |
| --- | --- |
| `core/cinematic.py` | `Film`, `Mesh`, `split`, the renderer |
| `core/modeling.py` | `Build`: lofts, lathes, tubes, bevelled solids, material tags |
| `characters/milo.py` | Milo hero model for stills and key art; static, not rigged |
| `characters/dog.py` | Golden retriever: skeleton, IK, trot, rotary gallop, shell fur |
| `environment/aircraft.py` | Cessna 172-class trainer and `coordinated()` flight attitude |
| `environment/balloon.py`, `physics/tether.py` | Latex balloon and simulated string |
| `environment/homestead.py` | House, hinged door with lever, garden, trees, meadow, farmland |

Voxel characters are drawn with `Stage.box` as before. `cinema/kit.py` scales them into metres.

## Low-usage film recipe for assistants

Render time costs no assistant usage. Reading source, printing logs and viewing images do. Do not read the engine or shaders to make a film.

0. For narrative films, lock a timed [story direction plan](STORY_DIRECTION.md), then test the animatic before expensive lighting or layout refinement.
1. Read this file and one shot in `examples/balloon_day.py` that resembles the one you need. Copy its structure.
2. Write one module per scene in the private project. Import, do not redefine:

```python
from frameforge.cinema.kit import film, acting, actor, breeze
from frameforge.characters import dog                    # pose, trot, gallop, draw
from frameforge.environment import homestead, aircraft, balloon
from frameforge.physics.tether import Tether

def scene(t):
    s = film(t, (1.6, .9, 7.4), (0, .8, 4), 42, sh=((0, .5, 4), 3))   # eye, target, lens, shadow window
    homestead.setting(s); homestead.lawn(s, s.cam[0])
    actor(s, (0, .04, 4), 0, t, acting(t, (0, "Curious"), (1.2, "Beam")))
    return s
```

3. Check framing once, all shots on one sheet, instead of rendering drafts: `python -m frameforge.quality.sheet MODULE out.jpg 270 shot:0.3,1.5 other:0.8`
4. Run `--preflight` and fix what it reports. Look at one more sheet only for the shots that changed.
5. Render once at full quality with `--workers 2` in the background, output to a log file, and wait with long sleeps. Do not poll for progress.
6. Verify with ffprobe and one motion sheet. Change sound or captions freely: cached shots are reused.

## Render speed

```sh
python -m frameforge story.json --draft --output draft.mp4      # 270 px, motion and framing
python -m frameforge story.json --fast --workers 2 --output film.mp4   # preview only: half frame rate, reduced shading
python -m frameforge story.json --workers 2 --output film.mp4          # delivery: full quality
```

- `--workers N` renders uncached shots in separate processes. Gains depend on core count. Start with one worker per two cores.
- `FRAMEFORGE_QUALITY` sets internal shading scale from 0.5 to 1. The default is 1, which is full quality with 8 shadow samples and dense foliage. Lower values also reduce those. Output size does not change.
- `--fast` halves the frame rate, frame counts and trims for you and sets quality to 0.6. Timing and sound stay the same.
- Optical-flow frame interpolation was tested as another shortcut and rejected: legs, tail and jaw showed double images.
- Keep the shot cache. Changing one shot module only rerenders its own shots, so give long films one module per scene.

How the CPU path stays fast, and what to preserve when extending it:

1. **One compiled program per material.** A software renderer evaluates every branch of a shader for every pixel. Meshes are grouped by material tag and `KIND` is a compile-time constant.
2. **Skin once.** Bones are applied once per frame on the CPU and shared by the shadow, base coat and all fur layers.
3. **Layers follow screen size.** Fur layer count, grass density and tree detail fall with distance.
4. **Cull small pieces.** `split()` partitions large static meshes.
5. **Blur at half size.** Lens blur and occlusion run at half resolution and clouds at quarter.

`assets/retriever_coat.npz` is the reduced coat surface. After changing the anatomy in `field()`, run `dog.sculpt()` (needs scikit-image and fast-simplification).

## Limits

Contact comes from inverse kinematics and declared markers, not a full collision solver. Voxel arms can stretch when a hand target is too far away, so keep reach under about 0.5 m. Cloth and hair do not collide.

## References

| Subject | Fact used |
| --- | --- |
| [EASA type certificate data](https://www.easa.europa.eu/es/downloads/7423/en) | Cessna 172R span 10.998 m, propeller 1.905 m |
| [University of Minnesota gaits](https://vanat.ahc.umn.edu/gaits/rotGallop.html) | Rotary gallop: two hind contacts, flight, two fore contacts, flight |
