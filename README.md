# FrameForge

[![Voxfinch channel banner: Milo above a moonlit block city](docs/media/voxfinch-banner.jpg)](docs/media/voxfinch-banner.jpg)

**Tell an AI assistant your story. It makes the film with this engine, step by step, on your computer or in the cloud.**

[![Version](https://img.shields.io/badge/version-0.22.0-blue)](docs/HISTORY.md)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![OpenGL](https://img.shields.io/badge/OpenGL-3.3-5586A4)

FrameForge turns a script into an animated Short or film: people who walk, look, reach and speak, lit places, a camera with a reason, captions and sound. Everything is Python and OpenGL. No paid model, no Blender, no image generator.

![Stick people of the cinema style](stickman/cinema/media/people.jpg)

## Start in five minutes

**1. Get it.** This fetches only what you need; the whole repository with all example films is large.

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/mugdho2138/Frame-Forge
cd Frame-Forge
git sparse-checkout set stickman frameforge fonts docs tests .claude .github .cursor .vscode
```

**2. Set it up.** Windows: double-click `Setup.cmd`. Linux, Mac and cloud: `bash setup.sh`.

**3. Open the folder in your assistant and write:**

> Make a 40-second vertical film with this repository. My story: … Follow AGENTS.md. Show me the script first, then the preview, and wait for my yes each time.

| Assistant | How it finds the instructions |
| --- | --- |
| Claude Code (terminal, web, VS Code) | by itself: `CLAUDE.md` and the skill `/make-film` |
| GitHub Copilot in VS Code | by itself: `.github/copilot-instructions.md`, and the prompt `/make-film` |
| Codex and other tools that read `AGENTS.md` | by itself |
| Cursor | by itself: `.cursor/rules` |
| Gemini CLI | by itself: `GEMINI.md` |
| GitHub Codespaces | opens ready to use |
| A chat without a terminal | can write the plan and the code, but cannot render |

**Or by hand:**

```sh
python studio.py new my_film        # a small film that works already. Windows: studio new my_film
python studio.py plan my_film       # the shot plan and its critic, in seconds
python studio.py look my_film       # stills
python studio.py preview my_film    # the whole film, small and quick
```

Every command says what comes `NEXT`. [All steps](AGENTS.md) · [Write a plan](stickman/cinema/DIRECTOR.md) · [Build people, places and things](stickman/cinema/KIT.md) · [Final render, also free on Kaggle](docs/RENDER.md)

## What the engine does by itself, and what it does not

It keeps track of who is where with what in his hands, places cameras, moves people by recordings of real people, puts hands on the things they hold, and refuses to draw a plan in which somebody jumps, vanishes, is cut off or tells the ending too early.

It cannot tell whether a story is good or a place is beautiful. You and your assistant look at the preview for that.

## Three styles

| | `cinema` | `ink` | `block` |
| --- | --- | --- | --- |
| Look | jointed stick people, film light | flat ink people in a street | voxel world |
| Good for | story films, Shorts, long films | quick Shorts | nature, animals, action |
| Checked before drawing | story, camera, people, hands | camera and timing | geometry |
| Needs a graphics card | only for the final render | no | no |

## Block cinema

<p align="center"><a href="docs/media/rain-lane.jpg"><img src="docs/media/rain-lane.jpg" width="820" alt="A man walks through a rainy block village under a red paper umbrella"></a></p>

A block world filmed like a real movie: natural trees, detailed people, props built from their real mechanisms, real rain, and a camera that flows. [Style guide](docs/BLOCK_CINEMA.md) · [Scene source](frameforge/examples/rain_lane.py)

![Light moods: golden, noon, snow and moonlight](docs/media/block-looks.jpg)

## Stickman films

<p align="center"><a href="stickman/README.md"><img src="stickman/media/scenes.jpg" width="820" alt="Inked stick characters in a colourful 3D street, filmed vertically"></a></p>

Flat inked people in a detailed 3D world, made for vertical story films. Characters come from a small JSON file, lips follow a voice recording, and captions work in English, Hindi and Bangla. A two-core computer without a graphics card is enough. One camera without cuts, and a check that finds faults and rates a film before it is rendered. [Start here](stickman/README.md) · [Directing](stickman/DIRECTING.md) · [Make your own characters](stickman/CHARACTERS.md) · [Render speed](stickman/SPEED.md)

![The 18 ready characters](stickman/media/cast.jpg)

<p align="center"><a href="films/chorer_khata"><img src="films/chorer_khata/images/poster.jpg" width="260" alt="Five flats of one building, seen from outside"></a> <a href="films/six_thousand_trees"><img src="films/six_thousand_trees/images/poster.jpg" width="260" alt="A heart of yellow flowers in the middle of a wood, from the air"></a></p>
<p align="center">Two films made with it: <a href="films/chorer_khata">চোরের খাতায় ৫টা নাম</a> and <a href="films/six_thousand_trees">৬০০০ গাছের গোপন কথা</a></p>

## Cinema people

For long films with a short-film look: jointed bodies that move by recordings of real people, lit by torch, fire, fog and dawn. A shot plan is checked by a critic before a single picture is drawn. [Start here](stickman/cinema/README.md) · [Plan a film](stickman/cinema/DIRECTOR.md)

<p align="center"><a href="films/kanabhula"><img src="films/kanabhula/images/place-yard.jpg" width="820" alt="A grandmother and a boy at a clay stove at night, before a house with a straw roof"></a></p>

## Showcase

<p align="center">
  <a href="docs/media/balloon-day.mp4"><img src="docs/media/balloon-day.webp" width="324" height="576" alt="Balloon Day: a boy, a golden retriever, a red balloon and a light aircraft"></a>
</p>

<p align="center"><b>Balloon Day</b> · 40 seconds · 1080 × 1920 · 60 FPS · rendered on a 2-core CPU, no GPU<br>
<a href="docs/media/balloon-day.mp4"><b>Watch in full HD with sound</b></a> · <a href="frameforge/examples/balloon_day.py">Scene source</a> · <a href="docs/CINEMATIC.md">How it works</a></p>

### Frames from the film

<div align="center">

<table>
<tr><td><a href="docs/media/still-door.jpg"><img src="docs/media/still-door.jpg" width="200" alt="A dog bounds out of an opening door"></a></td><td><a href="docs/media/still-garden.jpg"><img src="docs/media/still-garden.jpg" width="200" alt="A boy walks a garden path with his dog and balloon"></a></td><td><a href="docs/media/still-flyover.jpg"><img src="docs/media/still-flyover.jpg" width="200" alt="An aircraft passes a balloon above the clouds"></a></td><td><a href="docs/media/still-aircraft.jpg"><img src="docs/media/still-aircraft.jpg" width="200" alt="A light aircraft in a banked turn over farmland"></a></td></tr>
<tr><td><a href="docs/media/still-chase.jpg"><img src="docs/media/still-chase.jpg" width="200" alt="A golden retriever galloping through a meadow"></a></td><td><a href="docs/media/still-leap.jpg"><img src="docs/media/still-leap.jpg" width="200" alt="The dog leaps to catch the balloon string"></a></td><td><a href="docs/media/still-reunion.jpg"><img src="docs/media/still-reunion.jpg" width="200" alt="The boy pets the dog"></a></td><td><a href="docs/media/still-portrait.jpg"><img src="docs/media/still-portrait.jpg" width="200" alt="Close portrait showing fur detail"></a></td></tr>
</table>

</div>

Every frame is geometry, light and code. Voxel characters share the screen with real-world objects: a furred dog with a planted gait, a latex balloon on a simulated string, a hinged door and an aircraft that banks from its flight path.

### Channel art

<p align="center"><img src="docs/media/voxfinch-logo.jpg" width="320" height="320" alt="Voxfinch logo: Milo in a navy coat and red scarf"></p>

The Voxfinch logo and banner are rendered by the engine too. Both use the [Milo hero model](frameforge/characters/milo.py) and take under a minute each on a 2-core CPU.

```sh
python -m frameforge.examples.voxfinch_logo logo.png
python -m frameforge.examples.voxfinch_banner banner.png --review crops.jpg
```

### Earlier film

<p align="center">
  <a href="docs/media/FrameForge-061.mp4"><img src="docs/media/lightkeeper.gif" width="216" height="384" alt="Two characters discover a swarm of fireflies in a forest"></a>
</p>

<p align="center"><b>The Lightkeeper</b> · 10 seconds · 1080 × 1920 · 48 FPS</p>

[Watch with sound (MP4)](docs/media/FrameForge-061.mp4) · [Download video](docs/media/FrameForge-061.mp4?raw=true)

[![Woodland scene, performance and lighting showcase](docs/media/lightkeeper.jpg)](docs/media/lightkeeper.jpg)

<details>
<summary>Character face development</summary>

[![Earlier and updated Iris facial model at matching poses](docs/media/Iris-Comparison.png)](docs/media/Iris-Comparison.png)

</details>

## Films

[The Broken Samurai](films/the_broken_samurai) is a block-style samurai film in progress: story, characters, render sheets, motion tests and scene code. It contains spoilers and has its own rights note.

[কানাভুলা (Kanabhula)](films/kanabhula) is the first long film with the cinema people: characters, places, code and voices of part one, pictures and shot plan of part two. [ভাওয়ালের মৃত রাজকুমার](films/bhawal) is the third stickman Short: characters, places and code. Both contain spoilers and have their own rights note.

## What you can build

| System | Capabilities |
| --- | --- |
| Characters | Custom voxel characters, hair, costumes, facial expressions, gaze, walk cycles and gestures |
| Environments | Forests, waterfronts, interiors, streets, vehicles, weather and lighting presets |
| Rendering | Instanced OpenGL geometry, reflections, shadows, atmosphere, bloom and depth of field |
| Direction | Timed script-to-shot planning, narration coverage, continuity preflight, camera paths and physical review |
| Editing | Frame-accurate trims, reverse playback, audio mix and outlined single-word captions |
| Performance | Static shadow reuse, GPU readback, shot caching and verified export reuse |
| Cinematic path | Smooth and skinned meshes, shell fur, glass, volumetric clouds, moving sun shadows |
| Review | Preflight geometry checks, labeled frame sheets and repeatable regression tests |

## Block films: quick start

Prerequisites: Python 3.12, FFmpeg and ffprobe (libx264 and libass), OpenGL 3.3 or Mesa EGL. No Blender or paid model API required. A GPU is optional; software rendering is supported and can be slower.

**Windows:** run `Setup.cmd` once, then use `.\Render.cmd` in place of `python -m frameforge` below.

**Linux or cloud workspace:**

```sh
git clone https://github.com/mugdho2138/Frame-Forge.git
cd Frame-Forge
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m frameforge --doctor
```

Render the short case-opening example and inspect the generated review sheet:

```sh
python -m frameforge example.json --draft --review --output preview.mp4
```

Render the woodland character animation (silent example) at production settings:

```sh
python -m frameforge lightkeeper.json --review --output lightkeeper.mp4
```

## Block films: make your own

Copy the example manifest, write a Python scene module with a `scene(t, **args)` function that returns a Stage, and specify shots and their edit order. See the [case scene](frameforge/examples/cue_demo.py) and [character performance](frameforge/examples/firefly.py).

```sh
python -m frameforge story.json --preflight
python -m frameforge story.json --draft --review --output draft.mp4
python -m frameforge story.json --only revised_shot
python -m frameforge story.json --review --output final.mp4
```

Drafts retain timing at 270 × 480; final output is 1080 × 1920. Set project width to 1080 for native Full HD and select the desired frame rate. Keep the private shot cache so edits can reuse clean footage. Match caption cues and the audio mix to the final timeline.

## Render the 40-second showcase

```sh
python -m frameforge.examples.balloon_day_audio balloon_day.wav
python -m frameforge balloon_day.json --workers 2 --output balloon_day.mp4   # full quality, 1080p, 60 FPS
```

Final renders shade every pixel at native resolution by default. Speed comes from work the viewer never sees: one compact shader per material, a single skinning pass, off-screen culling, parallel shots and a shot cache.

| Mode, 40-second film, 2-core CPU, no GPU | Time |
| --- | --- |
| Full quality (default) | about 35 min, estimated from sampled frames |
| `FRAMEFORGE_QUALITY=0.75`, used for the showcase | about 23 min |
| `--fast`, for previews: 30 FPS at reduced shading | 9.5 min |

Render time falls with more CPU cores, and an OpenGL 3.3 GPU is used automatically when present.

## Repository

| Package | Responsibility |
| --- | --- |
| [core](frameforge/core/) | Renderer and shaders |
| [characters](frameforge/characters/) | Character models and acting |
| [environment](frameforge/environment/) | Procedural sets and props |
| [physics](frameforge/physics/) | Motion, glass and scale |
| [cinema](frameforge/cinema/) | Camera and continuity |
| [editor](frameforge/editor/) | Captions, audio and editing |
| [quality](frameforge/quality/) | Preflight and audit |
| [pipeline](frameforge/pipeline/) | Production runner, caching and reviews |
| [examples](frameforge/examples/) | Sample scenes and films |
| [tests](tests/) | Regression tests |

## Documentation

[Documentation index](docs/README.md)

| Guide | Purpose |
| --- | --- |
| [Instructions for assistants](AGENTS.md) | The steps from an idea to the film |
| [Final render](docs/RENDER.md) | Kaggle, own computer, going on after a stop |
| [Block films with assistants](docs/ASSISTANTS.md) | Commands and prompt for the block style |
| [Production](docs/PRODUCTION.md) | Manifest fields, editing, cache and captions |
| [Story direction](docs/STORY_DIRECTION.md) | Script-to-screen planning, hook/payoff, continuity and animatic approval |
| [Direction](docs/DIRECTION.md) | Staging, camera, continuity and shot review |
| [Cinematic path](docs/CINEMATIC.md) | Real-world objects, fur, clouds and render speed |
| [Stickman films](stickman/README.md) | Ink characters in a real 3D world: 18 ready characters or your own, lip sync from a voice file, motion blur, English, Hindi, Bangla, fast render without a graphics card |
| [Realism](docs/REALISM.md) | Reference research, physical scale and motion checks |
| [Migration](docs/MIGRATION.md) | Running existing projects after v0.11 |
| [Development history](docs/HISTORY.md) | Previous releases and technical notes |

## Development

```sh
python -m unittest discover -s tests
python check.py
```

FrameForge provides procedural rendering, authoring tools and checks. It still needs authored choreography and visual review for each story. Automated checks cover declared markers and known failure cases; they cannot guarantee cinematic quality. Render performance depends on scene complexity, hardware and drivers.

## License

Original engine code and documentation are available under the [MIT License](LICENSE). Bundled Montserrat fonts retain their [SIL Open Font License](fonts/OFL.txt). Third-party dependencies retain their own licenses. Demo footage is provided for viewing; independent rights in external assets remain with their owners.

The `films` folder is not covered by this licence. Each film has its own rights note.
