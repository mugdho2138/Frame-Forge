# ৬০০০ গাছের গোপন কথা

A Bangla stickman Short of the YouTube channel [Inko Clips](https://www.youtube.com/@InkoClipsBD), 107 seconds, made with [FrameForge's stickman engine](../../stickman/README.md). Based on the true story of the English farmer Winston Howes, who planted six thousand oaks for his wife. Some scenes and people are imagined. [Watch it](video/six-thousand-trees.mp4).

> **Spoiler.** The pictures below show the ending.

![Frames of the film](images/frames.jpg)

| In `code` | What it holds |
| --- | --- |
| `country.py` | The valley: mountain, waterfall, farm, road, oaks and daffodils near and far, and how they grow |
| `people.py` | The people |
| `scenes.py` | Light of each season, props, and the key pictures that were approved first ([1](images/scenes-1.jpg), [2](images/scenes-2.jpg), [3](images/scenes-3.jpg)) |
| `film.py` | Places, acting, camera and captions |
| `timing.py`, `sound.py` | Script lines on the voice, and the sound mix |
| `run.py`, `cut.py`, `strip.py` | Rendering in parts, as it was done before the engine had `LEGS` |

The best place to look at is `class Drone` in `film.py`: road, balloon, man, heart and hill in one move of 19 seconds.

**What the next film should do better:** the places of this one are joined by short fades, which people feel as cuts. New films use `LEGS` and `camera.Take` instead, see [DIRECTING.md](../../stickman/DIRECTING.md).

The voice recording is not in the repository. To render the film, its owner puts it into `code` as `voice.wav`. The letter times in `asr.json` belong to that recording.

Everything here belongs to its owner, see [LICENSE.md](LICENSE.md).
