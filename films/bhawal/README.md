# ভাওয়ালের মৃত রাজকুমার

A Bangla stickman Short of the YouTube channel [Inko Clips](https://www.youtube.com/@InkoClipsBD), 103 seconds, made with [FrameForge's stickman engine](../../stickman/README.md). Based on the Bhawal sannyasi case. Some scenes, people and rooms are imagined.

> **Spoiler.** The code tells the whole story.

![The sixteen people](images/cast.jpg)

| In `code` | What it holds |
| --- | --- |
| `cast.py`, `sheet.py` | The sixteen people, and the sheet that shows them |
| `things.py`, `toy.py` | Fire, pyre, bier and elephant; the hill train, soft rain and the elephant's walk |
| `places.py` | Darjeeling, the sick room, the Buriganga with Ruplal House, three courts, the temple |
| `hook.py`, `shots2.py` | Light, props and crowds, and the key pictures that were approved first |
| `film.py` | Acting, one camera through thirteen legs, and captions |
| `timing.py`, `lips.py`, `sound.py` | Script lines on the voice, mouths of those who speak, and the sound mix |

`things.py` also uses `country.py` of [the second film](../six_thousand_trees).

Good places to look at in `film.py`: `chain` (the old camera seen from the new place), `paper_out` and `paper_in` (a telegram that flies across twelve years), `ring` and `clear` (a crowd in which everyone keeps his place and face) and `mood` (sun, rain and night in one shot).

The voice recording and the finished sound are not in the repository. To render the film, its owner puts the recording into `code` as `voice.wav` and runs `sound.py`. The letter times in `asr.json` belong to that recording.

Everything here belongs to its owner, see [LICENSE.md](LICENSE.md).
