# Block cinema: the Voxfinch house style

**This is the default look for new Voxfinch films.** A Minecraft-like block world, filmed like a real movie: detailed, well-dressed people, natural trees, real props, real weather, and a camera that flows. Reuse this kit. Do not redesign the look for each film.

![One unbroken shot in the house style](media/rain-lane.jpg)

`python -m frameforge.examples.rain_lane out.mp4 1920 24` renders the reference shot. Copy its structure for a new scene.

## What is blocky and what is real

| Part | Rule | Use |
| --- | --- | --- |
| Ground, walls, roofs, hills | One-metre blocks with painted 1/16 m texels; thinner beams, steps and tiles in the same materials | `environment/blocks.py`: `World`, `slab` |
| Trees | Natural: curved trunk, tapering forks, single leaves or petals. Never cubes | `tree(b, leaves, base, height, "cherry" / "summer" / "maple" / "pine")`, `fallen` |
| People | Our detailed jointed people: working face, fingers, layered clothes | `characters/folk.py`, `characters/wardrobe.py` (`kimono`, `haori`, `straw_hat`, `armour`) |
| Hand props and anything the story looks at | Built like the real object, measured against it | `environment/props.py`, `physics/reference.py` |
| Rain, snow, petals, drips | Real fall speeds and wind, stopped by umbrellas and roofs | `physics/weather.py` |
| Light | One tested mood, then small changes | `look(s, "golden" / "noon" / "rain" / "snow" / "moon")` |
| Wet ground and water | Mirrored scene below a surface | `mirror`, `water(wet="stone")` |

Long films are 1920 x 1080. Shorts are 1080 x 1920.

## The real-object rule

Every object the audience looks at is compared with the real one, in shape **and** in movement.

1. **Look it up first.** Add an entry to `physics/reference.py`: measured size, how it is built, how it moves, and the source. Mark guesses as `estimate`. `real("name", ...)` refuses an object with no entry, and refuses geometry outside the real range.
2. **Model the mechanism, not the outline.** The umbrella has 48 bamboo ribs, a stretcher for each one, a hub that slides on the shaft, and a fixed width of paper that must fold inward when it closes. Opening it is `umbrella(opening)`: the linkage decides every shape in between.
3. **Compare side by side.** `python -m frameforge.quality.compare wagasa out.jpg private_photo.jpg`. Check silhouette, part count, thickness, joints, and how light passes through.
4. **Give it weight.** `physics/carry.py` makes a held object follow the hand late, swing, and settle; wind pushes it. The grip never leaves the hand.
5. **Give it consequences.** Rain stops under the umbrella, drops leave the rib tips, a lantern swings and its light moves with it, wet stone reflects.
6. **Scale personal props by `props.FIT`.** Block people stand 2.0 m tall because of their large heads. Hand objects at true size look like toys next to them.
7. **Test the contact.** Example: `props.head_room` measures the gap between paper and hair. Sample it through the whole shot, especially in gusts.

## The flow rule

Inside a shot:

- Use one `cinema.flow.Move` per shot. Its speed never jumps at a key, it follows a subject slightly late, and it breathes like an operator. Never chain separate linear moves. No whip pans as transitions.
- The camera moves because something moves, is revealed, or changes in meaning. Otherwise it holds still.
- Pull focus with `flow.pull` when attention moves from one thing to another.
- Set `s.prev` and `s.shutter = 0.5` for camera blur. For a sword cut, a fall or a fast hand, wrap that shot in `flow.shutter(scene, t, fps)`: it blurs the people and props too. It costs one render per sample, so use it only where speed matters.
- `flow.bumps(camera, start, end)` must return an empty list.

Between shots, describe each side with `flow.Side` and run `flow.cut(name, out, into)`. It reports, in plain words:

- **Eye trace:** the next subject should be near where the viewer is already looking.
- **Screen direction:** something moving left keeps moving left.
- **Matched speed:** cut in the middle of an action, at a similar screen speed.
- **30 degree rule:** a new view must be clearly different in angle or size, or it looks like a skip.

A clean report is not proof of a good cut. Watch it at normal speed.

## Light

Each mood sets sky, sun, fog, exposure, light shafts and grade together. Then adjust per shot:

- `s.shafts`: sunlit air. 0.3 is clear haze, 1 is smoke. Against the light, start near 0.05.
- `s.tone`: shadow tint, highlight tint, contrast, saturation. Cool shadows and warm highlights separate people from blocks.
- `s.lamps`: at most eight. Put a lamp where a visible source is, and move it with that source.
- Keep one warm area and one cool area in most frames, with the face in the clearer one.

## Before showing a film

- Story and dialogue are approved first. Then character stills, a rough moving draft, and the full render, in that order.
- Look at the first, middle and last frame of every shot, plus 24 consecutive frames of every action.
- Check: hands touch what they hold, nothing passes through hair or clothes, feet stay planted, light comes from a visible source, every prop is explained.

## Limits

- Props cast solid shadows; paper lets light through on its own surface but does not tint the ground.
- Raindrops, drips and petals are not reflected in water.
- Reflections need the ground below the surface removed, and everything drawn in `mirror` must stand above it.
- Umbrella length, slope and shaft, the paper lantern, and petal speed are estimates. Replace them when a measured source is found.

## Sources

| Subject | Fact used |
| --- | --- |
| [Wagasa guide](https://www.gltjp.com/en/article/item/21211/) | About 1.10 m or wider; 48 ribs (bangasa), 44 (janome) |
| [Katana dimensions](https://swordsofnorthshire.com/blogs/theblade/katana-length) | Blade, curve, width and guard ranges |
| [Tea bowl](https://www.hibiki-an.com/sp/product_info.php/products_id/350) | 12 x 8 cm standard bowl |
| [AMS glossary](https://glossary.ametsoc.org/wiki/Raindrops), [raindrop speeds](https://hypertextbook.com/facts/2007/EvanKaplan.shtml) | Drop size and fall speed |
| [Continuity editing](https://www.adobe.com/creativecloud/video/hub/ideas/what-is-continuity-editing-in-film) | Eye trace, match on action, screen direction |
