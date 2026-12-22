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

## Rights

The engine is MIT licensed. The story, characters, pictures, videos and film code in this folder are not. See [LICENSE.md](LICENSE.md).
