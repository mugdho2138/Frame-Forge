# The director: how to plan a film

For whoever makes the next film, human or agent. Do these in order. Nothing is drawn before step 4.

1. Write the beats: what happens, why it follows from an earlier beat, what the viewer sees and feels.
2. `python -m stickman.cinema.director draft beats.json plan.json` chooses a first set of shots. Then direct: change what the story needs.
3. `... director fix plan.json plan.json` corrects what can be calculated and lists the rest with time, cause and correction. Repeat until `no fault found`.
4. In the film module: `PLAN = "plan.json"`, `P = Plan(PLAN)`, and in every scene `eye, at, fov = P.camera(T)` and `P.state(T)` for places, hands and clothes. Never type a second camera.
5. `python -m stickman.cinema.director film MODULE plan.json` looks at the real cameras, bodies and hands of the module, still without drawing. `HANDS(T)` in the module lists what is held: `[(who, "n" or "f", point)]`.
6. Animatic (`preview`), look at it, one approval by the owner, then `produce` on the graphics card.

The critic finds broken craft. It gives no marks and cannot tell whether a story is good: watch the animatic for that.
A correction names what must be drawn again. Captions and sounds: nothing. A camera: that shot only.

## The plan (JSON; metres, y up, +z towards the usual camera, seconds)
| Part | What it holds |
| --- | --- |
| `aspect` | `9:16`, `16:9` |
| `style` | `one_take`, `long` (longest shot without a `hold`), `zooms`, `limits` |
| `question` | `{ask, asked, answered}`: what the opening makes the viewer want to know, and when he is told |
| `secrets` | `{what, words, shown, thing, by}`: words no caption may say before the picture shows it at `shown` |
| `places` | name: `{hour, solids: {name: [x0,x1,y0,y1,z0,z1]}}` |
| `people` | name: `{place, at, face, tall, low, wears}`; `low` 1 stands, .72 sits, .35 lies |
| `props` | name: `{place, at, size, by, is, moves}`; `by`: who has it |
| `beats` | `{id, from, to, because, see, feel}`; for `draft` also `{place, on, for, cue}`, `for` one of act, thing, place, go, talk, learn, feel, wait |
| `events` | `{t, dur, do, who, what, to, place, is, sound}`; do: walk, run, sit, lie, stand, reach, grasp, turn, open, operate, release, give, put, look, react, say, gasp, appear, exit, wear, time, set |
| `shots` | `{id, from, to, beats, place, sees, why, join, join_why, cue, hold, moves, later, until, camera}`; the first of `sees` is the subject |
| `captions` | `{from, to, text, said}`; `said`: when the voice says it |
| `sounds` | `{t, what}` |

Camera keys: `{t, on: [...], size, angle, up, x, fov}` (the place is calculated; sizes ecu cu mcu ms mls fs ws ews), `{t, eye, at, fov}`, or
`{t, beside: who, off, aim, fov}`, which goes along with somebody and does not stop at a key. One key is a camera that stands still.

Joins: `flow` (one camera goes on), `cut` (on an action, look or line), `match`, `sound` (heard first), `dip` (time passes in black), `dissolve` (nobody in both pictures). No whip, flash, shake, zoom.

## Hands
`contact.touch(S, "n", at, handle, cam, size)` puts the drawn palm on a thing as the camera sees it; `both` for two hands; `Grip(reach, take, let)` says when the hand goes, holds and lets go, and moves the thing only in between. `contact.miss` measures it. People still move by recordings only.

## What the owner has said and the critic holds to
The hook asks its question within 4 seconds. A talk is not cut. Few moves in. The camera never makes one dizzy (28 degrees a second at most). Nobody vanishes or jumps. Captions low, never on a face, Bengali digits. Never the back of a head. No walk that was calculated.
Example: `films/kanabhula/code/film2_plan.py` (`sheet` shows the same scenes before correction).
