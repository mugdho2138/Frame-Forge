# The Broken Samurai

A block-style samurai film for the YouTube channel Voxfinch, about 20 minutes long. It is made with FrameForge.

> **Spoilers.** This folder holds the whole story, including the ending.

## What is here

| Folder | What it holds |
|---|---|
| [STORY.md](STORY.md) | The full story, 16 scenes, with the new opening |
| [images/characters](images/characters) | The whole cast, Tetsu's seven outfits, soldiers, villagers, expressions, katana |
| [images/render_sheets](images/render_sheets) | The newest render sheet in 3 parts, plus the walk and the door step by step |
| [images/frames](images/frames) | The 30 frames of the opening in full HD |
| [images/older](images/older) | Earlier versions of the opening |
| [videos](videos) | Fast motion tests with temporary voices and sound |
| [voices](voices) | The temporary computer voices |
| [code](code) | The film itself: characters, places, acting, camera, light, name intros, sound |

## Status

- Done: story, characters, render sheet and fast motion test of the opening (1 min 33 sec)
- Next: Tetsu tries to get up while he counts
- Later: final voices, full-quality render, the other scenes

## Run it

From the `code` folder, with FrameForge installed:

```
bash draft.sh          # fast test pictures of the whole opening, in out/fast
bash draft.sh 28 34    # only seconds 28 to 34
bash render_frames.sh  # the 30 full HD frames, in out/frames
python build_sheets.py # the render sheets, after the frames
mkdir -p out && python sound.py   # the sound mix, in out/sound.wav
```

The name intros use the font Noto Serif CJK Bold. New temporary voices (`voices.py`) need `kokoro-onnx` and its two model files.

### Direct 1080p video

From the same folder, use `python plate.py out/battle.mp4 --start 31 --frames 30 --fps 30` for a one-second battle benchmark. For the first minute use `python plate.py out/opening.mp4 --start 0 --frames 1800 --fps 30`. Pick a fresh filename for each run.

This exports a silent clean plate with the opening fades and dawn transition. Add titles and sound separately. It renders at native 1920 × 1080 with the engine's normal multisampling. The stills script uses a separate 2× supersampled path. Leave FRAMEFORGE_DRAFT, FRAMEFORGE_SAMPLES and FRAMEFORGE_QUALITY unset for standard output. The timer reports setup and encoding as well as throughput after the first frame. Long shots amortize set construction and shader compilation.

On hardware OpenGL, rigid characters with up to 64 bones can use GPU transform feedback. Set FRAMEFORGE_GPU_POSE=0 before starting Python to compare with CPU posing. Weighted meshes still use CPU skinning.

## Rights

The engine is MIT licensed. The story, characters, pictures, videos and film code in this folder are not. See [LICENSE.md](LICENSE.md).
