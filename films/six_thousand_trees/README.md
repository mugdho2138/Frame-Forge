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

Good places to look at in `film.py`: `Out` (round the old man and straight back out of the wood), `Drone` (road, balloon, man and heart in one move), `PG` (from the arrow to the flower by the house), `End` (from the chair up to the whole heart) and `twin` (one man in two places).

Two short fades are left, at 0:21 and 1:01, where years pass and nothing in the pictures matches. A new film should use a match there too, see [DIRECTING.md](../../stickman/DIRECTING.md).

[The thumbnail](images/thumbnail.jpg) is made from the same scene and people (`thumb_bg.py`, then `thumb.py`).

The voice recording is not in the repository. To render the film, its owner puts it into `code` as `voice.wav`. The letter times in `asr.json` belong to that recording.

Everything here belongs to its owner, see [LICENSE.md](LICENSE.md).
