# Render speed

Run `python -m stickman speed` once (`Setup.cmd` does it for you). It times real frames on your computer, tries several numbers of workers, and with a graphics card also both ways of smoothing edges. The fastest is kept and used by every film afterwards. Run it again after a new graphics card or driver.

## Measured

1080 x 1920, processor only, 2 threads of a 2.3 GHz server processor, no graphics card, the same 480-frame film including start-up and encoding:

| Version | 16 s film | Seconds a frame |
| --- | --- | --- |
| Before the speed work | 163 s | 0.34 |
| Now | 125 s | 0.26 |

A 30-second Short takes about 4 minutes on that machine. More cores shorten it, because each core draws its own pieces.

Built-in Intel or AMD graphics are used automatically when their driver is installed. That and separate graphics cards have not been measured with this engine yet; the speed test tells you what yours does.

### Version 0.20, heavy shots

Six hard frames of the second film (a valley with a wood, flowers and mountains, up to 8 million triangles in view), one core:

| | Seconds a frame |
| --- | --- |
| 0.19 | 1.41 |
| 0.20.1 | 1.32 to 1.38 |

A profile shows that about three quarters of what is left is plain drawing of pixels. A processor cannot do that much faster. What can:

## A graphics card

Any engine that renders a film in minutes does it on a graphics card. This one uses a card by itself as soon as its driver is there.

- **Your own computer.** Most Intel and AMD processors have graphics built in. Run `Setup.cmd`, or `python -m stickman speed`, and read the line `drawn by`.
- **A free one, and the owner's choice for every full render.** [KAGGLE.md](KAGGLE.md) has the steps. [`notebooks/Stickman_GPU.ipynb`](../notebooks/Stickman_GPU.ipynb) runs in Google Colab and on Kaggle.

Measured with the 7-second film `hello` at 1080 x 1920, everything included:

| | Time |
| --- | --- |
| Kaggle, one Tesla T4, 4 processor threads | 35 s |
| 2 processor threads, no card | 99 s |

About 20 of the 35 seconds are the start: loading and lighting the street. The processor is now what holds the card back, and more than 2 to 4 workers do not help there. Built-in graphics have not been timed yet.

The heaviest ten seconds of the film of the six thousand trees, 285 frames:

| | Time | Of it, frames after the start |
| --- | --- | --- |
| Kaggle | 97 s | about 0.16 s each |
| 2 processor threads, no card | 232 s | |

Two enlarged parts of the picture from both looked the same.

## After a change

Run the same command for the whole film again. Finished pieces are kept in `~/.cache/frameforge/pieces` (4 GB at most), and each piece whose pictures are unchanged is taken from there. Measured on the 4-second test: 52 s the first time, 9 s with nothing changed, 14 s with one caption changed.

## Faster still

| Choice | Effect |
| --- | --- |
| Install the newest Intel, AMD or NVIDIA driver | Lets the graphics part draw instead of the processor. Check the line `drawn by` in the speed test. |
| `--fps 24` | A fifth fewer frames than 30, with the look of cinema |
| `test` and `strip` before `film` | Find mistakes in seconds, render the full film once |
| `--start 8 --end 12` | Only this part |
| Run the same command again after a stop | Finished pieces are kept, only the rest is rendered |
| Close browsers and editors; plug in a laptop | Every core is free |

`--scale 1.2` does the opposite: slightly finer lines for more time.

## Why it is quick

- Sky light, sun shadows and reflections of everything that stands still are worked out once and stored.
- The world is cut into 5 m cells. Only cells in the picture are drawn, and closed walls never draw their backs. In large sets a cell that stands behind something is left out too (`visible.py`).
- People are drawings that change twelve times a second and are remembered while they are held.
- Shaders are built without the effects a surface or a frame does not use, because a processor runs both sides of every branch.
- The film is cut into short pieces and each free worker takes the next one, so a heavy shot does not leave cores idle.
