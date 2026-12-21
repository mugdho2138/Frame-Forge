# FrameForge

**Cinematic 3D voxel animation, built with Python and OpenGL.**

[![Version](https://img.shields.io/badge/version-0.12.0-blue)](docs/HISTORY.md)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![OpenGL](https://img.shields.io/badge/OpenGL-3.3-5586A4)

FrameForge is a lightweight, code-driven animation framework for short films, storytelling, educational animations and vertical video. Build reusable characters and detailed 3D sets, direct shots in Python, and render a finished edit with narration, sound and captions. Use it with Codex, Claude Code, Muse, Gemini or any assistant that can execute code.

## Showcase

<p align="center">
  <a href="docs/media/balloon-day.mp4"><img src="docs/media/balloon-day.gif" width="216" height="384" alt="A boy, a golden retriever, a red balloon and a light aircraft"></a>
</p>

<p align="center"><b>Balloon Day</b> · 40 seconds · 1080 × 1920 · 60 FPS · rendered without a GPU</p>

[Watch with sound (MP4, 720p preview)](docs/media/balloon-day.mp4) · [Scene source](frameforge/examples/balloon_day.py) · [Cinematic render path](docs/CINEMATIC.md)

[![Door, aircraft, gallop and reunion shots from Balloon Day](docs/media/balloon-day.jpg)](docs/media/balloon-day.jpg)

Voxel characters share the frame with real-world objects: a furred dog with a planted gait, a latex balloon on a simulated string, a hinged door and a light aircraft that banks from its flight path.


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

## What you can build

| System | Capabilities |
| --- | --- |
| Characters | Custom voxel characters, hair, costumes, facial expressions, gaze, walk cycles and gestures |
| Environments | Forests, waterfronts, interiors, streets, vehicles, weather and lighting presets |
| Rendering | Instanced OpenGL geometry, reflections, shadows, atmosphere, bloom and depth of field |
| Direction | Camera paths, hand contact, physical scale and continuity checks |
| Editing | Frame-accurate trims, reverse playback, audio mix and outlined single-word captions |
| Performance | Static shadow reuse, GPU readback, shot caching and verified export reuse |
| Cinematic path | Smooth and skinned meshes, shell fur, glass, volumetric clouds, moving sun shadows |
| Review | Preflight geometry checks, labeled frame sheets and repeatable regression tests |

## Quick start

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

## Make your own film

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
python -m frameforge balloon_day.json --fast --workers 2 --output balloon_day.mp4   # 1080p, 30 FPS
python -m frameforge balloon_day.json --workers 2 --output balloon_day.mp4          # 1080p, 60 FPS
```

Measured on a 2-core cloud CPU with no GPU, for all 2445 frames of the film:

| Mode | Time |
| --- | --- |
| First version of the cinematic path, 60 FPS | about 75 min (estimated from sampled frames) |
| Optimized, 60 FPS | about 23 min |
| `--fast`, 30 FPS | 9.5 min |

CPU shading time falls as cores are added. Any OpenGL 3.3 GPU is used automatically. The [GPU notebook](notebooks/FrameForge_GPU.ipynb) targets a hosted NVIDIA runtime and has not been benchmarked yet.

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

## Using AI assistants

Give your assistant this repository URL and your script or voice track. Ask it to read [AGENTS.md](AGENTS.md) and [docs/ASSISTANTS.md](docs/ASSISTANTS.md), research unfamiliar objects, build a shot plan, run preflight, inspect the actual previews and render the final MP4. A chat must have a compatible execution environment to render video.

[Documentation index](docs/README.md)

| Guide | Purpose |
| --- | --- |
| [Assistant workflow](docs/ASSISTANTS.md) | Setup, reusable prompt and efficient production |
| [Production](docs/PRODUCTION.md) | Manifest fields, editing, cache and captions |
| [Direction](docs/DIRECTION.md) | Staging, camera, continuity and shot review |
| [Cinematic path](docs/CINEMATIC.md) | Real-world objects, fur, clouds and render speed |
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
