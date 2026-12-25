# Directing a stickman film

Read this before you write a film. It holds what went wrong in the first two published films and how to get it right the first time. An assistant (Claude, Codex, Gemini or another) must follow it without being asked, and repair its own faults before it shows anything to the owner.

## The order of work

| Step | What to do | Go on when |
| --- | --- | --- |
| 1. Script | Research the subject. Hook in the first sentence, one thought in each line, a reason to stay until the end. | The owner approves it |
| 2. Shot plan | A table with one row for each spoken line: what is seen, who acts, what the camera does. Rate each row (below). Rewrite each row under 9. | Every row has 9 or more |
| 3. Pictures | One still for each row, in one sheet: characters, places, light. | The owner approves them |
| 4. Film code | Put the words on the times of the recording, fill in `SHOW` and `LEGS`, write the camera with `camera.py`. | It runs |
| 5. Check | `python -m stickman check my_film --output check.jpg`. Repair every line, look at the whole sheet, rate it by eye (below). Repeat. | It says `ready to render` and your own rating is 9 or more |
| 6. Movement | `python -m stickman test my_film --output test.mp4`: small and quick. | The movement is right |
| 7. Film | `python -m stickman film my_film --output film.mp4 --audio sound.wav`. It runs the check again and refuses a film that fails. **Run it on Kaggle's graphics card by yourself, as [KAGGLE.md](KAGGLE.md) says.** | |

Do only the step that was asked for. If one scene has to change, change that scene and leave the others alone.

## The camera

**It never cuts and never fades.** A soft fade between two pictures is felt as a cut. A cloud or a view of the sky put between two scenes is felt as a cut too.

**It always moves, and always calmly.** Movement is what makes these films. A camera that stands still is dull, one that swings makes people dizzy.

| | Calm | Too much |
| --- | --- | --- |
| Turning | up to 45 degrees a second | 58 to 125 were called dizzying |
| Travelling | up to 1.1 times the distance to the subject in a second | above that it rushes |
| Looking up | up to 22 degrees | higher shows only empty sky |
| One view of one thing | up to 3.5 s in the first 10 s, then up to 6 s | people scroll away |

**It circles what it looks at.** The subject stays still in the picture while the world turns behind it. That feels rich and is easy to follow. Use it for nearly everything:

```python
from stickman.camera import Orbit, Path, Take

# (second, what it circles, distance, heading, height angle, lens)
MEET = Orbit((0.0, (1, 1.3, -9), 7.0, -20, 9, 45),
             (3.0, (1, 1.3, -9), 3.4, None, 4, 42),      # None: the turn goes on at one even speed
             (6.0, lambda t: walker(t), 4.0, 35, 6, 44))  # the point may move
RISE = Path((5.0, eye, aim, 46), (9.0, eye2, aim2, 50))   # for flights that circle nothing
CAMERA = Take(MEET, RISE)                                 # one camera; the moves overlap by 0.8 s or more
```

A long turn needs time. Half a circle takes 5 seconds or more. If there is no time for it, choose places that need a smaller turn.

**From one place to the next**, best first:

1. **Fly there.** Both places are in the same world and lie on the way: `Take` joins the moves. From the hill to the house, down into the garden, to one flower. From the chair up into the air. Nothing is better than this.
2. **Match.** The place or the year has to change: put the same person, or the same thing, in the same spot and the same size in both pictures, and let the world round him change in half a second. A hat becomes the same hat on an empty chair. A man in his yard becomes the same man in his field. `camera.twin` gives the second view, `LEGS` with `"match"` does the rest, and `check` looks whether the two really match.
3. **Something passes close by** (`"trunk"`, `"wall"`). Only when neither of the others is possible, and only where such a thing belongs. The owner saw such dark panels in test pictures and did not like them, and `check` reports them.

```python
LEGS = [(0.0, "yard"), (35.6, "field", "match")]          # second, name for load(name), how the place changes
FIELD = Path(*[(t, *twin(YARD(t), man_in_yard, man_in_field)) for t in (34.6, 35.6, 36.1)], ...)
```

`films/two_places.py` is a complete example.

**The same place must look exactly the same** when it is built twice, for example once with growing trees and once light for the air. The trees must stand in the same spots with the same size and the same detail, or the wood jumps, and people see it. In the second film a different number of trees left out changed every other tree: move away what is in the camera's way after all random numbers are drawn, never before.

## What is seen

- **A crowd keeps its faces.** Choose each person's looks from his own number, never from his distance to the camera, or people turn into others when the camera moves. Places the camera comes too close to stay empty for the whole scene (`ring` and `clear` in [the third film](../films/bhawal/code/film.py)).
- **Light changes through the frame.** For rain, evening or lightning inside one place, set `Frame.mood` and keep the sun of the set. Do not change the set's own mood.
- **Try ten seconds on the graphics card first.** Some faults do not show on a processor. A short full-size piece finds them before the whole film is rendered.
- **Show it when it is said.** When the voice says "the man in the balloon", he is in the picture, large enough to see his face, at that word. List it in `SHOW`, and the check looks after it.
- **A person in the first second.** An empty road or wood makes people scroll on, however beautiful it is.
- **The great moment gets time.** The thing the whole story leads to is seen whole, in the middle, the right way up, with the camera almost at rest for two seconds.
- **Do not give it away.** Nothing seen earlier may show the surprise.
- **Lead the eye.** Before a new thing comes, someone looks or points at it. The man looks down, then we see what he sees.

## People

- Legs and feet are straight when someone stands. Heights and proportions stay as in the bundled cast.
- Only the one who speaks moves the lips. While a narrator speaks, nobody does.
- Nobody trembles. A head and a body move only when they act.
- Someone who sits is inside the chair, between its arms, with the feet on the ground.
- Beard, glasses and shadows leave the eyes free. Nothing brown or dark lies around them.
- Each person has clothes, hair and colours of their own. No flags on clothes.

## Compare every frame with real life

The owner's rule: **before a frame is shown, ask how this looks in reality, and make the frame match.** A shawl that covered a sitting boy from chin to shoes was a brown sack to him. Go through this list for each picture:

- **Body:** how does a real person sit, stand, run, hold, tie, lift? Where are knees, elbows, feet and seat? Do it yourself if unsure. Every limb must be explained.
- **Hands:** a hand that holds, ties or leans touches the thing. No hand in the air beside a door, a knot or a face.
- **Clothes:** they hang from the shoulders, fall down, and show the body under them. A cloth never becomes one flat blob.
- **Face:** no arm, cloth or prop before the eyes or mouth, unless the story needs it.
- **Light:** each light has a source that could be there: sun, torch, lantern, fire. Light and shadow agree with it.
- **Size and distance:** people, doors, boats and trees have true sizes; far things are smaller and paler.
- **Season and place:** crops, water, mud, clothes and sky fit the month and the hour, and stay the same through one scene.
- **Age and height:** people of one age stand on level ground at one distance, heads on one line. A friend who is lower or farther away looks like a child. Clothes and first beard show the age.
- **Measure it:** run the film's check (`films/kanabhula/code/opening_check.py`) before a sheet: heights, ground, faces covered by arms, cloth or other people. Then look at every picture in full size, not only at the sheet.
- **At first glance:** look at the small picture for one second. If any shape cannot be named at once, draw it again.

## The world

- Everything is a solid, detailed 3D thing in its own real colour: grey roads, green grass, brown bark. Only people have ink lines. Leave `Frame.ink` at 0 outdoors.
- Snow, sky and white walls need shade and detail, or they look unfinished.
- Things that must be recognised from the air, such as a path, are wide and bright enough to be seen there.
- Every word on a sign is spelled correctly and can be read.
- Look at each picture for things that float, stick into each other or stand alone without a reason.

## The thumbnail

1080 x 1920 for a Short, made from the scene and the people of the film. One great picture (the heart), one large face that looks at it, two or three huge words that ask a question, one red arrow. Keep words and faces away from the edges, and nothing over the great picture. It must be clear at the size of a stamp, and the film must keep what it promises.

## Rate it honestly

`check` measures what can be measured. The rest is seen only by looking. Open the sheet it writes and give each question 0, 0.5 or 1:

1. Would I stop scrolling in the first second?
2. Do I see what the voice says, at the moment it says it, all the way through?
3. Does the camera move the whole time, and never fast?
4. Is there no place where I notice a cut or a fade?
5. Does something new come before I get bored?
6. Do the people look alive, and does nothing tremble or bend wrongly?
7. Is the great moment seen whole and long enough?
8. Is every picture detailed, without empty or unfinished parts?
9. Are captions readable, spelled correctly and clear of faces?
10. Do I want to see the end, and is it worth it?

Below 9, repair the lowest answer first and look again. Tell the owner your rating, what costs the missing points, and what you have not been able to check. Pictures do not show how a movement feels: say that a person has to watch the film once with sound.

The second film shows what this is worth. With seven fades, one rushed turn and a last scene that stood still, the owner gave it 8 and `check` gave 6.9. After the fades became flights and matches, the turn went and the camera rose at the end, he called it perfect.

## Time and usage

The first two films were rendered five and six times and used about a tenth of a week of the owner's assistant plan each. Aim for half of that. Render time itself uses no tokens. Long conversations, pictures, repeated renders and waiting do, because the whole conversation is read again at every step.

**What was repaired after a render, and where it has to be caught now**

| The owner said | Catch it in |
| --- | --- |
| "There is a cut", a fade, a sky or cloud between scenes, a dark panel | `check` |
| Too much or too little camera movement | `check`, then `test` |
| "Why don't you show the man of the balloon?" | Shot plan and `SHOW` |
| Nobody in the opening, a scene that is too long | Shot plan and `check` |
| The heart was not upright or not whole, legs were bent | One still of that moment |
| A tree jumped when the place changed | One still from each side of the change |

**A budget for one film**

| | At most |
| --- | --- |
| Conversations | One new one for each film. Begin with the script, not with the old film |
| Files to read first | This file and one bundled film |
| Script and shot plan | Two rounds, in text. Rate the plan and repair it before any code |
| Pictures looked at | One sheet at the start and six single stills later |
| `check` | As often as needed: read its text, open its sheet once |
| `test` | One |
| Full render | One, and one more after the owner's notes. His notes are collected and repaired together |

- Give long commands enough time and wait for them once. Do not ask again and again whether a render has finished.
- Print little: the last lines of a render, not all of them.
- Do only what was asked. No sheets he did not ask for, no second look at what he has approved.
- Rendering takes minutes, a check takes seconds. Never render the full film to find out whether something works.
- **Always give the film command for the whole film again after a change.** Pieces of 0.8 seconds whose pictures are the same as in the last render are taken from there, so one changed scene costs only that scene. Changing the time of the voice or the renderer changes everything.
- Two workers for two processor cores. Nothing else heavy beside a render: it runs out of memory.
- From the air, use light far copies of trees and flowers. A full wood of near trees triples the time of a frame.
- One place in memory at a time: that is what `LEGS` does.
- Full renders run on Kaggle: [KAGGLE.md](KAGGLE.md). Write and check it in chapters of about a minute.
- Quality comes before speed. After a change of the renderer, compare full-size frames of an old film before and after, and look at the places that differ most.
