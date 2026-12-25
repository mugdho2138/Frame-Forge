# FrameForge

FrameForge is a Python and OpenGL renderer for short 3D voxel films. It combines reusable characters, hand-directed performances, procedural sets and cinematic lighting.


## Unreleased · Block stories

New folder [`blockstory`](../blockstory/README.md): block people with drawn faces, lanterns, houses and rooms for vertical story films, one film file for two renderers (FrameForge, and a small C++ and ISPC ray tracer with lamp shadows), captions word by word, and a 5-second example. Nothing in the other styles changed.

## v0.22.0 · One door for every assistant

`studio.py` leads from an empty folder to the finished film: doctor, new, plan, check, look, preview, approve, render. Every command says what comes next, and nothing is rendered that nobody has approved. A film is now a plan and a page that says how people, places and things look; [`kit.py`](../stickman/cinema/kit.py) does the rest: walking, looking, reaching, holding, speaking, faces, light of the hour, captions. [AGENTS.md](../AGENTS.md) is the one set of instructions for Claude Code, Copilot, Codex, Cursor and Gemini. People gather speed and slow down. The critic also sees heads that are cut by the side of the picture. `setup.sh` installs what is needed; opencv was missing in the list of packages.

## v0.21.0 · The director and the cinema people

Films are planned and judged before anything is drawn: [`stickman/cinema/director.py`](../stickman/cinema/DIRECTOR.md) drafts shots, calculates cameras, follows people, props, clothes and time through the whole film, and names every fault with its time, cause and correction. Preview and final render refuse a plan with faults. New for the cinema people: movement from recordings, faces that glide between moods, hands placed by the drawn palm, lighting in C (39 times faster on one core), an animatic without light in about 100 seconds for a minute of film, and one command that renders, resumes after a stop and draws only what changed. The first film of Kanabhula and the plan of the second are in [films/kanabhula](../films/kanabhula).

## v0.20.4 · Light that changes in one shot

A `Frame` can carry its own `mood`, so sun, rain and night follow each other smoothly inside one place. Before, the light could jump where two rendered pieces meet. Black dashed lines, which graphics cards drew on surfaces 16 metres away, are gone. `check` can compare a thing that stays while the place changes (`SAME`) and understands people who lie down. New clothes and beards for characters. The code of the third film is in [films/bhawal](../films/bhawal).

## v0.20.3 · Full renders on Kaggle

`stickman/kaggle.sh` renders a film on Kaggle's graphics card with one line and stops when no card draws or the picture is not full size. [KAGGLE.md](../stickman/KAGGLE.md) tells an assistant how to do it without being asked.

## v0.20.2 · Kaggle

Tested on a Tesla T4: the GPU notebook finds the driver on Kaggle. The speed test no longer takes finished pieces for new work.

## v0.20.1 · Full quality again

Version 0.20 saved time in the motion blur and drew triangles of two materials with a shader for one. Both left hard edges in blurred parts and where snow meets rock. Every pixel has the full blur again, and mixed triangles the full shader.

## v0.20 · Only what changed

A film that is rendered again takes every piece whose pictures are unchanged from the last render, so repairing one scene costs only that scene. Large sets leave out what stands behind something, and grass, crowns and cliffs have shaders of their own: a few hundredths less time on a processor. `check` reports dark panels between places. A notebook renders stickman films on a free graphics card. DIRECTING.md has a budget of time and usage for each film.

## v0.19.1 · Matches

A film can change its place while a person stays in the same spot and size of the picture: `LEGS` with `"match"` and `camera.twin`. `check` looks whether the two pictures really match. The film of the six thousand trees is in its final version, with flights and matches in place of fades, and DIRECTING.md has what was learned from it.

## v0.19 · One camera, and films that check themselves

`stickman/camera.py` has moves that never cut: `Orbit` circles a subject at an even speed, `Take` joins moves, and `LEGS` changes the place of a film behind something that passes the camera, with one place in memory at a time. `python -m stickman check` measures the camera at every frame, looks at small pictures, names each fault with its second and repair, and rates the film; `film` refuses what is below 9. [DIRECTING.md](../stickman/DIRECTING.md) holds the order of work and everything learned from two published films. Trees, flowers and lines of light can grow during a film, leaves take the colour of the season, and grass, rock and foliage have finer surfaces. The two films are in `films/`.

## v0.18 · Stickman people, voice and evening light

New body proportions with straight legs and flat feet. New clothes (open shirt, hoodie, suit, pyjama, jersey, kameez) and hair (curly, messy, pony, braid), shoes, lipstick and lashes, all from JSON. `Voice` finds every word in a recording and moves the lips. Camera and moving things blur by their own speed without smearing onto a nearer person. The sky can change during a film, and long films need much less memory. See [the guide](../stickman/README.md).

## v0.17 · Stickman films

[A folder of its own](../stickman/README.md) for ink characters in a real 3D world: characters from JSON, your own drawings on them, a street kit with English, Hindi and Bangla shop boards, shaped lettering, and a separate fast renderer that uses every processor core or the graphics card. `python -m stickman speed` times the choices on your computer and keeps the best. Other paths are unchanged.

## v0.16 · Fast motion tests

See a new minute in minutes, not in half an hour: `python -m frameforge.pipeline.fast my_film:scene 0 60 --output test.mp4`. The renderer now skips slivers thinner than a fraction of a pixel, cuts large sets into cells, poses rigid characters faster and keeps its cloud texture on disk. A fine object such as a blade always keeps most of its surface. Several characters can share one skinned mesh and each keeps its own pose. New PIXEL material and block costume helpers.

## v0.15 · Block cinema, real props and flow

[Block cinema](BLOCK_CINEMA.md) makes the block-world film look a permanent kit: block materials, natural trees, five light moods, wet-ground reflections, jointed people (`folk.py`) and period clothing (`wardrobe.py`). Hero props are built from real mechanisms and refused when they leave the real size range. Rain, drips, snow and petals use real fall speeds and stop under umbrellas. Carried objects have weight. `cinema/flow.py` adds continuous camera moves, focus pulls, cut checks and an open shutter that blurs people and props. The renderer gains oiled paper, light shafts, a grade, up to eight lamps, dissolves, a second shadow window, facades, skin, wood and steel. New renderer controls are off by default.

## v0.14 · Story direction and continuity

[Story direction](STORY_DIRECTION.md) adds a timed, machine-checked director's plan: full narration coverage, explicit hook and payoff, shot-specific visual events, continuity state, research references and exact correspondence to the edit. Use `python -m frameforge.cinema.story story-plan.json` before rendering. A manifest can opt into the checks with `story_plan`. Character models, shaders and final render settings are unchanged. The plan supports, but does not replace, actual visual review.

## v0.10 · Metric scale, physics and faster review

[Real-world reference workflow](REALISM.md) adds a reusable clearance, grounding and prop-size contract per shot, plus measured gravity and buoyancy helpers. Run `python production.py story.json --preflight` before rendering. Review sheets are cached against the exact encoded movie and timeline. Final render settings are unchanged. Legacy productions can opt into physical contracts incrementally.

## v0.9 · Claude Code, Muse and other coding assistants

[Start here](ASSISTANTS.md) for setup, a reusable prompt, and a character animation test. Run `python production.py --doctor` to identify the renderer. Use `--review` for labeled frames from the actual movie. The runner caches static shadow depth and verified exports, tracks local imports and uses pipelined readback on hardware. Final resolution and encoding settings are unchanged.

## v0.8 · Reusable shots and rewind editing

[Run the cloud or local example](PRODUCTION.md) with `python production.py example.json --draft --output preview.mp4`. Save clean takes once, then change the edit, sound or outlined captions without rendering the scene again. This release also adds anchored glass fractures, shard motion, hand poses, driver and street details, plus reverse timing tests.

## v0.7 · Direction and continuity

Use the [shot guide](DIRECTION.md) to plan each beat and attach the [motion checks](../frameforge/cinema/direction.py) to new scenes. The [street set](../frameforge/environment/streets.py) adds a seeded city block, branching trees, parked cars and a delivery truck with a driver, rolling wheels and steering. Run `python -m unittest test_direction` to test the new checks.

## The Lightkeeper · v0.6.1

Milo stops on a woodland footbridge when a firefly lands on his hand. Iris watches him, then looks up as the forest lights up.

<p align="center">
  <a href="media/FrameForge-061.mp4"><img src="media/lightkeeper.gif" width="216" height="384" alt="Silent preview of Milo and Iris discovering a swarm of fireflies"></a>
</p>

**[Open the full film with sound](media/FrameForge-061.mp4)** · 10 seconds · 1080 × 1920 · 48 fps · [Download MP4](media/FrameForge-061.mp4?raw=true)

The looping preview is silent and runs at 12 fps. Use the MP4 for the original timing, footsteps and score. If GitHub shows a file page, select **Download raw file**.

[![Four frames from the woodland walk, the firefly landing and the final reveal](media/lightkeeper.jpg)](media/lightkeeper.jpg)

## Iris · Before and after

The **top row** shows v0.6. The **bottom row** shows v0.6.1 at the same moments. Iris has a tapered jaw, arched brows, amber eyes and a smile that follows Milo’s reaction. Her braids, costume and surroundings stay the same.

[![Iris looking ahead, following the light and smiling, with the earlier design above the revised face](media/Iris-Comparison.png)](media/Iris-Comparison.png)

[Explore the face model](../frameforge/characters/iris_face.py) · [Read the shot timeline](../frameforge/examples/firefly.py) · [See the woodland set](../frameforge/environment/grove.py)

## Getting started

Rendering requires OpenGL 3.3 or a compatible software renderer. You can use the project with any coding assistant that can read and edit a repository. No model API or Blender installation is required.

## First preview

Run from the repository root. Windows users can run Setup.cmd. On Linux with Mesa EGL installed, run the following commands.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python preview.py 9.52 11.75 17.21 30.2
python check.py
```

Look in rev/ for the four stills. The check samples all 30 Harbor shots and nine showcase frames and checks for blank or repeated images. Review motion separately.

## 0.6.1 · The Lightkeeper

Render a ten-second character study with two siblings and a firefly on a woodland footbridge. From the project root with the environment activated, run

```sh
python firefly.py 216
python firefly.py
python firefly_audio.py
```

The first command renders fourteen review stills in rev/. The second renders 480 unique timeline samples at 1080 × 1920 and 48 fps. The final command generates stereo sound and combines it with the video in rev/FrameForge-061.mp4. For a faster draft use `python firefly.py 540 24` for the middle step. The music and effects are synthesized locally. No voice model or captions are needed for this dialogue-free example.

### Reuse the walk and woodland

```python
from grove import grove
from profiles import CAST
from motion import Walk
from cast import person, V

def approach(t):
    s = grove(t, seed=21)
    look = CAST["milo"]
    gait = Walk(t, steps=6, period=.45, length=.8)
    z = look.height * gait.travel
    person(s, t, (0, 0, z), look=look, gait=gait, mood="Curious", blinks=(.8, 2.8))
    s.spots.append((0, z, .55))
    s.cam = (V(.5, 1.5, z+5.9), V(0, 1.8, z), 47)
    return s
```

- Walk travels along local +Z to the specified stopping point. Scale travel by the profile height. When turning a straight walk, rotate the travel vector with the character. The gait assumes flat support. Slopes, turning in place and general obstacle avoidance still need authored contacts.
- Use the curl and braid profiles or change width, depth (vertical face scale), spacing, eye_line and eye_size in a Look. The existing profiles retain their proportions. Pass bend, dip, turn and reach_mix to person with a gait for body acting and gradual hand targets.
- grove.py caches seeded geometry. The -11 and -12 material values select plank and bark grain in paint.frag. Stage.spark accepts world XYZ and glow intensity for a single bright point. firefly.py shows one hand-relative landing and a timed swarm.
- Run `python check.py` to sample the earlier scenes, test world-space foot drift and check the new shots. These checks cannot judge acting quality or every possible intersection.

[Disney Look Development](https://www.disneyanimation.com/process/look-development/) informed the layered ground cover and surface treatment. [Disney Modeling](https://disneyanimation.com/process/modeling/) informed character proportions and costumes. [Animation Mentor's walk tutorial](https://www.animationmentor.com/blog/tutorial-animating-sneak-walk-cycle-with-personality/) informed the walk phases, timing offsets and asymmetric reactions.

## Harbor example

The included timeline runs 66 seconds. It defaults to generated music and effects. To restore the original performance locally, copy dialogue.wav and words.json from your Harbor project before rendering. Use 24 kHz mono PCM16 audio and a JSON array of rows like `[1.2,1.6,"Hello","M"]` in seconds. Speaker codes M, B and G drive mouth motion for the mother, boy and guard. N is narration. Audio and captions are local inputs.

Install FFmpeg with libx264, AAC, libass and FFprobe. In your activated environment run the following steps. Full resolution renders may take time.

```sh
python score.py
python render.py 0 30
python assemble.py
python audit.py
```

This creates Three-Flashes-Harbor.mp4 at 1080 × 1920 and 48 fps. To replace only shot 13 run `python render.py 13 14` and repeat assembly and audit. Montserrat is bundled under fonts/OFL.txt.

## Working together

Give any assistant AGENTS.md and your brief. Use a private working copy for new films. The bundled example is authored Python. Changing narration alone will not direct a new film.

Maintainers can run `git pull --ff-only` before editing. Review the staged diff and commit only shared code on main. Run `python publish.py` to test the committed snapshot and push it to the configured origin. To run it automatically after each main commit in a trusted clone, enable the hook with `git config --local core.hooksPath .githooks`. Disable it with `git config --local --unset core.hooksPath`. Requires authenticated write access. A failed check or push leaves the local commit intact. Retry publish.py after resolving the problem. Other users pull updates with `git pull --ff-only`.

## Using this repository with an assistant

Open [Frame-Forge](https://github.com/mugdho2138/Frame-Forge) in a coding workspace with access to this private repository, or clone it with authenticated Git.

```sh
git clone https://github.com/mugdho2138/Frame-Forge.git
cd Frame-Forge
```

Give the assistant this starting prompt.

> Read AGENTS.md and README.md. Use the existing FrameForge engine. Run the preview checks, then plan the shots from my script. Keep episode files private. For engine changes, test and publish only the reviewed code to this repository and verify the commit.

The automatic hook is local to each clone. A chat with no repository access cannot push updates.

## 0.4 · Cast, sets and atmosphere

Run `python showcase.py 320` for a quick nine-panel sheet or `python showcase.py 1024` for the 3104 × 3872 version. Both write rev/FrameForge-04.png. Each column follows one story. The rows move from an establishing shot through a full-body view to a reaction. Each frame uses 2× linear supersampling.

For a new cast and mood, keep a named Look and seed stable across shots. This example takes the headset character out of the alley and places her in the shrine.

```python
from dataclasses import replace
from profiles import CAST
from worlds import world
from cast import person, V

lead = replace(CAST["nova"], coat="5b2258", accent="ffa536")
s = world("shrine", "frost", "snow", t=1.0, seed=23)
person(s, 1.0, (0, 0, 0), look=lead, mood="Curious")
s.spots.append((0, 0, .65))
s.cam = (V(.4, 2, 6.4), V(0, 2.3, 0), 48)
```

Use the existing Renderer.frame(s) with this stage. See showcase.py for output orientation and image saving.

- profiles.py defines ribbon, wool and headset silhouettes, costume geometry, hair, height and color palettes. Use the default kid role with a Look. The legacy captain and guard remain separate roles.
- worlds.py provides shrine, cabin and alley sets. Pick amber, frost or electric lighting and clear, leaves, snow or rain weather. Wet reflections belong to the alley pavement. Weather particles are visual effects with no accumulation or collision.
- showcase.shot accepts a story index (0–2), view (2 wide, 0 full, 1 close), time in seconds, an optional tuple of cast name, location, light and weather, and optional progress from 0 to 1. Progress blends the performance independently of the lens. The three example props and hand targets are authored for their respective shots. Recheck framing when swapping characters.
- check.py also tests the nine compositions, animated variation and deterministic scenery across weather changes. The checks catch blank or duplicate frames. They cannot assess the story or rule out every intersection.

### Design references

[Disney visual development](https://www.disneyanimation.com/process/visual-development/) informed the linked cast and world palettes. [Disney lighting](https://www.disneyanimation.com/process/lighting/) informed the separate mood controls. [Disney layout](https://www.disneyanimation.com/process/layout/) informed the three camera distances. [Character design notes](https://people.wku.edu/joon.sung/edu/anim/3d/theory/good_character.html) informed the emphasis on readable silhouettes.

### Version 0.6 rendering notes

The Lightkeeper keeps the walking, gestures, expression timeline and soundtrack from 0.5. The camera pulls back slightly for the landing. Use the same sample times when reviewing different versions.

- The face front is at local Z = 0.55. Keep hair faces away from that plane where they overlap exposed skin. The previous side panels shared the skin depth and could change which surface won the depth test during a head turn. The hairline test in check.py checks axis-aligned front faces in each bundled Look.
- Iris uses layered bangs, a brass barrette and tapered interlocking braids. Their motion is procedural and does not include collision solving.
- The woodland stores its fixed geometry in Stage.fixed. StaticSet computes conservative bounding boxes for boxes and triangles once and culls them separately for each camera and shadow view. Put moving props and actors in Stage.data as usual. The checks compare clipped and unclipped frames at four times.
- Set Stage.film to 1 for the woodland lighting treatment, including directional backlight, light shafts and restrained saturation. The shafts approximate scattered light through a world-space mask. They do not trace individual leaves. The hair and leaf shading tags are -13 and -14. The other bundled sets use their original lighting.

### 0.6.1 · Iris

Only Iris uses the new facial model. Her profile selects `face_model="iris"` to use the sculpted jaw, animated eyelids, tapered eyebrows and compact smile in iris_face.py. The reaction timing in firefly.py lets her notice Milo before looking up. Other profiles retain the standard face. The clip uses the same camera path, walking, wardrobe, hair geometry, environment and audio as 0.6.

## Version 0.12 · Cinematic path

Adds an optional photographic render path, a golden retriever, a light aircraft, a balloon with a simulated string, a country house and Balloon Day. Adds `--fast` and `--workers`, and an `anchor` rule so tracking shots measure camera speed relative to their subject. Existing Stage films use the original renderer. See [CINEMATIC.md](CINEMATIC.md).

### 0.12.1

Full-quality shading is the default on every device. Adds cinema/kit.py, the quality.sheet contact sheet command and a low-usage recipe for assistants.

## Version 0.13 · Voxfinch channel art

Adds time-of-day lighting to `Film` (`sky = DAY`, `SUNSET` or `NIGHT`), the Milo hero model in characters/milo.py, and two still examples: examples/voxfinch_logo.py and examples/voxfinch_banner.py. The banner is composed for YouTube's phone, desktop and TV crops. Milo is a static model in this version; he has no walk or facial rig. Daytime films render as before.
