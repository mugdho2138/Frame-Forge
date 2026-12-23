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

## Faster still

| Choice | Effect |
| --- | --- |
| Install the newest Intel, AMD or NVIDIA driver | Lets the graphics part draw instead of the processor. Check the line `drawn by` in the speed test. |
| `--fps 24` | A fifth fewer frames than 30, with the look of cinema |
| `test` and `strip` before `film` | Find mistakes in seconds, render the full film once |
| `--start 8 --end 12` | Only the part you changed |
| Run the same command again after a stop | Finished pieces are kept, only the rest is rendered |
| Close browsers and editors; plug in a laptop | Every core is free |

`--scale 1.2` does the opposite: slightly finer lines for more time.

## Why it is quick

- Sky light, sun shadows and reflections of everything that stands still are worked out once and stored.
- The street is cut into 5 m cells. Only cells in the picture are drawn, and closed walls never draw their backs.
- People are drawings that change twelve times a second and are remembered while they are held.
- Shaders are built without the effects a surface or a frame does not use, because a processor runs both sides of every branch.
- The film is cut into short pieces and each free worker takes the next one, so a heavy shot does not leave cores idle.
