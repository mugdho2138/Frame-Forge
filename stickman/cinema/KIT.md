# film.py: how things look

`plan.py` says what happens ([DIRECTOR.md](DIRECTOR.md)). `film.py` says only how the people, places and things of the plan look. Everybody then walks, looks, reaches, holds, speaks and feels by himself, from the plan. Start from the film that `studio.py new` makes; it uses everything on this page.

```python
from stickman.cinema.kit import *
M = Movie(__file__, globals())
M.cast(...)            # one Who for every name in people
@M.set("room") ...     # one for every place
@M.thing("cup") ...    # one for every prop, unless its plan says "drawn": false
M.ready()              # last line
```

## People

![Hair, clothes and beards to choose from](media/people.jpg)

```python
nila=Who(Look(name="nila", skin="d79c6c", hair="2a1c18", style="bun", lashes=True, low="none", scarf="", low_color="d9b36a", trim="8a2f2f"), top="2f7a6b", low="saree", neck="saree", sleeve="half", feet="bare")
```

- Hair: `Who(hair="sajib" | "baba" | "dadi" | "muffler" | "monkey")`, or leave it out and give `Look(style="short" | "curly" | "spiky" | "bun" | "long" | "pony" | "braid" | "bald")`.
- Body: `neck` shirt, knit, genji, jacket, saree, kidknit; `sleeve` full, half, none; `legs` a colour, `"s" + colour` for shorts, empty with `low="lungi"` or `"saree"`; `feet` bare or shoe.
- Face: `beard` moustache, full, stubble, with `beard_color`; `glasses="round"`; `age` 0 to 1; `belly` around .95.
- Height comes from the plan (`tall`). Give everybody his own colours, so that he is known at a glance.

## Places

`def room(s)` or `def room(s, hour)` builds into `s`, in the metres of the plan: y up, +z towards the camera, the ground at y = 0. Colours are `hexc("8a6f55")`; numbers above 1 with `GLOW` give light.

| Call | Makes |
| --- | --- |
| `s.box(centre, size, colour, WOOD)` | boards, walls, furniture |
| `s.tube([points], radius, colour, PLAIN, sides, cap=True)` | poles, wires, jars, wheels |
| `s.grid(points, uv, colours, CLAY)` | any bent surface: cloth, hills, bowls |
| `return [nature.trunk_tree(3).done([[x, y, z, turn, size, 1, 1, 1, 0, 0]])]` | trees; also `bamboo`, `banana`, `date_palm`, `tuft` (grass), `straw_stack`, `boat` |

Materials: `PLAIN` painted, `WOOD` with grain and dark, choose light colours, `CLAY` plaster and concrete, `TIN` metal, `GROUND` earth and grass, `WATER`, `TAR` road, `STRAW`, `BARK`, `PLANT`, `GLOW`.

`@M.set("room", inside=True)` has the light of a room, without it the light of open land; `hour` in the plan makes it day, evening or night. One more lamp: `lamps=[Lamp("spot", from, to, (r, g, b), cone=50, haze=.1, reach=8)]`.

What a camera must not enter or look through goes into `solids` of the plan, with the same numbers.

Build the floor and walls larger than you think: the wide shot sees far. Put in what people really have there: ten small true things say more than one large one. Finished, rich places to learn from: `films/kanabhula/code/places.py` (field, road, yard, water) and `rest.py` (`room`, `stall`).

## Things

`def cup(s)` is built round its own middle; the hand holds that middle, and the plan places it. `def door(s, how)` also gets its state (`is` in the plan). A part that turns or slides: `@M.grip_at("door") def handle(T): return (x, y, z)` tells where the hand holds it at every moment; `perform.turned()` calculates it from the angle of a door.

## Sound

`sounds/steps.wav` is played where the plan says `steps`. `voice.wav` or `voice.mp3` beside `film.py` is the whole narration or dialogue; lips follow it when every `say` in the plan has its `text`. Under a voice the other sounds step back.

## Limits, so that you plan round them

- People are seen from the front to the side, never from behind.
- Nobody lies down, fights, dances or climbs yet. Sitting down in sight looks weak: let him sit already, or cut on the movement.
- One hand is moved for one thing at a time; a thing for two hands needs two `reach` events with `"hand": "near"` and `"far"`.
- Animals, cars and crowds are things you build; they do not move by themselves. Give a moving thing `set` events, or draw it in the place.
