# Stickman films

Flat, inked cartoon people in a detailed 3D world, filmed by one flowing camera. For vertical story films such as YouTube Shorts, in English, Hindi, Bangla or any language you have a font for. No graphics card is needed.

![The bundled characters](media/cast.jpg)

![Scenes from the two bundled films](media/scenes.jpg)

**Two kinds of people.** The classic ones are described here. The upgraded ones, with joints, real recorded movement and film light, are in [cinema](cinema/README.md).

## Start

**Windows:** download the repository, open the `stickman` folder and double-click `Setup.cmd`. It installs what is needed and times your computer. Then, in a terminal in this folder:

```bat
Render.cmd hello
Render.cmd hello C:\path\to\voice.mp3
```

The film appears in `stickman\out`.

The whole repository is large. This fetches only what these films need:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/mugdho2138/Frame-Forge
cd Frame-Forge
git sparse-checkout set stickman frameforge fonts
```

**Any system**, from the repository folder, with Python 3.12 and FFmpeg:

```sh
pip install -r requirements.txt
python -m stickman speed                                             # once: find the fastest settings here
python -m stickman sheet --output cast.png                           # every character with its name
python -m stickman new my_film                                       # copies films/hello.py
python -m stickman strip stickman.films.my_film --output strip.jpg   # eight moments side by side
python -m stickman test stickman.films.my_film --output test.mp4     # small and quick, to judge movement
python -m stickman check stickman.films.my_film --output check.jpg   # finds faults and rates the film
python -m stickman film stickman.films.my_film --output film.mp4 --audio voice.mp3
```

Look at the strip and the test first. `film` runs `check` by itself and renders only what is rated 9 or better; `--anyway` renders all the same.

**Read [DIRECTING.md](DIRECTING.md) before you make a film.** It has the order of work, the rules for the camera and the list for rating your own film.

## Make a film

`films/hello.py` is a complete film in about 60 lines. A film has:

| Part | What it says |
| --- | --- |
| `WORDS` | Each caption and the second it is spoken. Take the times from your voice recording. |
| `build()` | The street, its light (`NOON`, `GOLDEN`, `NIGHT`) and the vehicles. Built once, then kept. |
| `MOVE` | The camera: second, point it circles, distance, heading, height, lens. It never cuts. |
| `SHOW` | Who must be seen while which words are spoken. `check` looks whether it is true. |
| `LEGS` | Only for films in several places: when the place changes and how. |
| `frame()` | Who stands where and in which pose at this second. |

Metres everywhere, Y is up, the street runs along Z. A person is about 1.7 m tall. The pavement is 0.17 m high and starts at x = 4.4.

```python
happy = stick.Pose(turn=0.3, mouth="grin", eyes="happy", hr=(0.40, 0.25))
s.person("alex", stick.act(h, (0, calm), (2.5, happy)), (1.0, 0, -9.0))   # changes pose at 2.5 s, with a small overshoot
s.person("maya", stick.walk(h), (5 - h, 0, -9.0))                          # walks
```

`Pose` holds hands (`hl`, `hr`), feet, `turn`, `lean`, `brow`, `lids`, `gaze`, `eyes` (dot, wide, happy, shut), `mouth` (flat, smile, grin, sad, o, a, e, m, teeth, shout), `sweat`, `tear` and `prop` (cup, phone, bag). `films/dhaka_lane.py` is a longer example with traffic, a tea stall and falling petals.

## One camera, no cuts

`camera.py` has the moves: `Orbit` circles a subject at an even speed, `Path` flies through points, `Take` joins several moves into one. With `LEGS` a film changes its place or its time of day while a person stays in the same spot of the picture (`match`), or behind something that passes close to the camera. See `films/two_places.py`.

![A man waits by day, and the same man in the same spot stands there at night](media/match.jpg)

## A film that checks itself

```text
$ python -m stickman check my_film --output check.jpg
REPAIR  20.2 to 21.6 s: the camera looks up into empty sky. Keep the subject or the ground in the picture
REPAIR  73.3 to 74.5 s: the view turns 125 degrees a second and makes people dizzy (45 is calm). Give this turn 2.8 times as long, ...
rating 6.5 of 10: repair it first; 9 and no line with REPAIR are needed
```

It measures the camera at every frame and finds cuts, fades, dizzy turns, rushing, standing still, empty pictures, scenes that stay too long, an opening without people, and people who are spoken about but not seen. A 71-second film is checked in about 40 seconds on two processor cores. It cannot judge a story or the beauty of a drawing.

## Let the voice lead

`Voice` finds when each word is spoken and moves the lips, from the recording and its text alone:

```python
v = Voice("voice.mp3", ["He lost his phone.", "Maya found it!"])
start, end = v.lines[1]                              # put poses and camera keys on these times
s.person("maya", pose, at, lips=v.lips(t))           # None while nobody speaks
```

It follows punctuation, so write the lines as they are spoken. Change the recording and a film built on these times follows it.

Motion blur is on in every film. The camera and everything that travels blur by their own movement, and what the camera follows stays sharp.

## Evening into night

The light of a set can change while the film runs. Give the set a new mood in `world()` and the sky picture, fog and sky light follow it. Each new sky is made once and kept, so move in steps, about 14 from dusk to night, not on every frame:

```python
def world(kit, t):
    q = round(min(1, t / 10) * 14) / 14                                      # dusk to night in ten seconds
    w = kit["world"]
    w.mood = replace(w.mood, sky_zenith=tuple(a + (b - a) * q for a, b in zip(DUSK, NIGHT)))
    return w
```

## Two whole films

- [চোরের খাতায় ৫টা নাম](../films/chorer_khata): five flats in one building, 71 seconds
- [ভাওয়ালের মৃত রাজকুমার](../films/bhawal): a prince who came back from the dead, thirteen places in one camera, 103 seconds (code only)
- [৬০০০ গাছের গোপন কথা](../films/six_thousand_trees): a valley, a wood that grows, a heart seen from the air, 107 seconds
- [New YouTube channel](new-youtube-channel): English Shorts, one folder for each video, with a light tracer of its own. Video 1: a car falls into a river, 57 seconds

Video and film code are there to learn from. They belong to their owner and are not under the licence of the engine.

## More

- [Directing: camera, scenes and rating](DIRECTING.md)
- [Make your own characters](CHARACTERS.md)
- [Languages and fonts](LANGUAGES.md)
- [Render speed](SPEED.md)

## Limits

The engine has one ready set, a street. Other places need their own geometry; the two films show a building and a countryside. At most four lamps at once, and night scenes need lamps placed for each shot. The engine mixes no sound: give it a finished voice or mix with `--audio`.

Fonts are under the SIL Open Font License, see `fonts/`. Code follows the repository [licence](../LICENSE).
