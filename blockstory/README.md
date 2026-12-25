# Block stories

Vertical story films with simple block people, drawn faces, warm lamps and fast cuts. Everything is code: no Blender, no game client, no AI video.

![Four shots of Lantern Town](media/lantern-town.jpg)

```sh
python -m blockstory look    blockstory.lantern_town     # stills of every shot, seconds
python -m blockstory preview blockstory.lantern_town     # small and rough, to judge movement
python -m blockstory film    blockstory.lantern_town --voice voice.wav     # 1080 x 1920, 24 fps
```

Results go to `blockstory/out/`. `--fps 30`, `--size 720x1280`, `--times 1.2 3.4` and `--out file` change the usual values.

## Make a film (instructions for the assistant)

1. **Story.** Write the script, about 3 to 3.5 words a second. First line: one strange rule everybody lives with. Then the one person it goes wrong for. Plant a detail early that returns at the end. Show the script to the person and wait for a yes. Original characters and places only: never a known game, film or channel.
2. **Voice.** Use the recording the person gives. Never put in a robotic stand-in. Take the start of every word from it and fill `WORDS`. The voice is the clock: every cut and every action starts on a word.
3. **Film file.** Copy `lantern_town.py` to `my_films/NAME.py` (git ignores that folder) and run it as `my_films.NAME`. Set `DUR`, `CUTS`, `WORDS`, `HOT`, `SHOTS`, `PLACES`.
4. **Shots.** One idea a shot, usually 1 to 2.5 seconds. Three or four places, used again from new sides. Somebody is large and readable from the first frame. Show each thing when it is named, so the story works without sound.
5. **Look.** Run `look`, open the picture and repair: caption over the lantern or a face, somebody cut off, a hand inside a thing, feet that slide, a face too dark to read.
6. **Preview**, show it, wait for a yes. **Then** one full render.

## What is in the kit (`kit.py`)

| Call | Makes |
| --- | --- |
| `add(boy=face(mouth='smile'))` | a drawn face. `look` eyes, `lid` 0 to 1, `brow` + worried, - angry, `mouth` smile, sad, flat, wobble, o, none; `tear`, `old`, `lash`, `wide`, `pupil` |
| `add(sign=tag('12','YEARS'))` | a small sign with two lines |
| `person(s,M,skin,top,leg,face,hair,...)` | a block person, `M` on the ground; gives back both hands for `lantern` |
| `h_boy h_old h_lady h_man h_girl` | hair and hats |
| `lantern(s,M,life,t,tag)` | a lantern; `life` 0 to 1 is the flame |
| `house tree wallroom books` | places |
| `s.B(M,position,size,colour,...)` | any other rounded block; `cyl=1` makes it round, `e` makes it shine |
| `s.lamp(position,radius,colour,power)` | a light |

Set per shot: `s.eye`, `s.at`, `s.fov`, `s.focus`, `s.ap` (blur), `s.sky`, `s.exp`, `s.sun`, `s.box`. Put things that never move between `s.still=True` and `s.still=False`. At most 8 lamps and 64 drawings.

Walking without sliding: speed = 2 x 1.9 x sin(swing) x w / 3.14, with swing .42, w 5.2 and speed 2.5 as in `street`.

## Two renderers, one film file

Measured at 720 x 1280 on two processor threads without a graphics card, the same 120 frames:

| `--engine` | Seconds a frame | |
| --- | --- | --- |
| `ff` (usual) | 0.65 | FrameForge. Lamps cast no shadows |
| `cpp` | 5.5 | ray tracer in C++ and ISPC: soft lamp shadows, knit, clouds. Linux only; first `sh blockstory/cpp/build.sh` |

A graphics card has not been measured.

## Open work, in this order

1. **Lamp shadows in `ff`**, the largest difference in the picture. `frameforge/core/shaders/cine.frag` adds lamps in `for(int i=0;i<nL;i++)` without a shadow test. Add depth maps for the two strongest lamps of a frame, behind a switch that is off by default, so that no other film changes. Compare with `--engine cpp`.
2. Knit and wallpaper stripes for `ff` (`cpp/trace.ispc`, `mat==2` and `mat==3`), and clouds in the evening sky.
3. Hair that looks less like separate lumps.
4. More acting: pointing, sitting down, picking up, turning to somebody.
5. A sound track beyond the voice.

The people here are not those of [Block cinema](../docs/BLOCK_CINEMA.md). Do not mix the two.
