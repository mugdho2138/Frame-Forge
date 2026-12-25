# plan.py: what happens, when, and from where we see it

1. Write the beats: what happens, why it follows from an earlier beat, what the viewer sees and feels.
2. Write the events: who does what with what, second by second.
3. `python studio.py plan my_film` chooses shots and cameras (`draft`), corrects what can be calculated (`fix`) and lists the rest with time, cause and correction. Repeat until `PLAN good`.
4. Then direct. When a shot should be another one, write it yourself: put a finished `shots` list into the plan and leave out `draft`.

The critic finds broken craft. It gives no marks and cannot tell whether a story is good: watch the animatic for that.
A correction names what must be drawn again. Captions and sounds: nothing. A camera: that shot only.

## The plan (metres, y up, +z towards the usual camera, seconds)
| Part | What it holds |
| --- | --- |
| `aspect` | `9:16`, `16:9` |
| `style` | `one_take`, `long` (longest shot without a `hold`), `zooms`, `limits` |
| `question` | `{ask, asked, answered}`: what the opening makes the viewer want to know, and when he is told |
| `secrets` | `{what, words, shown, thing, by}`: words no caption may say before the picture shows it at `shown` |
| `places` | name: `{hour, solids: {name: [x0,x1,y0,y1,z0,z1]}}` |
| `people` | name: `{place, at, face, tall, low, wears}`; `low` 1 stands, .80 sits |
| `props` | name: `{place, at, size, by, is, moves}`; `by`: who has it |
| `beats` | `{id, from, to, because, see, feel}`; for `draft` also `{place, on, for, cue}`, `for` one of act, thing, place, go, talk, learn, feel, wait |
| `events` | `{t, dur, do, who, what, to, ...}`, see below |
| `shots` | `{id, from, to, beats, place, sees, why, join, join_why, cue, hold, moves, later, until, camera}`; the first of `sees` is the subject |
| `captions` | `{from, to, text, said}`; `said`: when the voice says it |
| `sounds` | `{t, what}` |

## Events: everything people do

| `do` | Also give | What you see |
| --- | --- | --- |
| `walk`, `run` | `to: [x, y, z]`, `dur` | 1.3 m a second is a walk, 3.5 a run; he starts and stops softly |
| `look` | `at_what`: a person, a thing, `[x, y, z]`, `down`, `up`, `left`, `right`; `mood` | eyes first, then the head |
| `say` | `text`, `dur`, `at_what` | lips move; others need a `look` or `react` within 2.5 s |
| `react`, `gasp`, `smile`, `laugh`, `cry`, `think` | `mood`, `strength` 0 to 1 | the face glides there. Moods: calm, content, joy, smile, surprise, wonder, worry, fear, sad, anger, doubt, tired, think |
| `reach` | `what`, `dur` .5 to .8, `hand`: near or far | the hand goes to the thing |
| `grasp` | `what`, right after `reach` | it closes |
| `lift` | `what`, `to`: low, chest, out, mouth, eyes, ear | the thing comes along |
| `put` | `what`, `at: [x, y, z]` | it stands there from now on |
| `release` | `what` | he lets go |
| `open`, `close`, `turn`, `operate` | `what`, `is`: the new state | only while he holds it |
| `sit`, `stand` | `low`: .80 for sitting | better: let him sit from the beginning |
| `appear`, `exit` | `place`, `at` | only at a cut |
| `wear` | `wears` | only where time passes |
| `time` | `place`, `hour` | the light changes |
| `set` | `what`, `at`, `is` | a thing changes by itself, only at a cut |

`sound: "name"` in an event names its sound; list it in `sounds` with its second. A prop somebody has from the start: `by: "name"`. A prop that stays where it is, such as a clock or a door: `moves: false`.

## Cameras and joins

Camera keys: `{t, on: [...], size, angle, up, x, fov}` (the place is calculated; sizes ecu cu mcu ms mls fs ws ews), `{t, eye, at, fov}`, or
`{t, beside: who, off, aim, fov}`, which goes along with somebody and does not stop at a key. One key is a camera that stands still.

Joins: `flow` (one camera goes on), `cut` (on an action, look or line), `match`, `sound` (heard first), `dip` (time passes in black), `dissolve` (nobody in both pictures). No whip, flash, shake, zoom.

## What the critic holds to

The hook asks its question within 4 seconds. A talk is not cut. Few moves in. The camera never makes one dizzy (28 degrees a second at most). Nobody vanishes or jumps. Heads are whole. Captions low, never on a face, and in Bangla with Bangla digits. `run`, `open`, `close`, `put` and `gasp` need a sound.

Examples: the plan in every new film; `films/kanabhula/code/film2_plan.py`, a horror film with 21 shots (`sheet` shows it before correction).
