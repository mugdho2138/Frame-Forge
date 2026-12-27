# Sable: rules for every video

Read this before making anything. These are Mugdho's rules.

## 1. Everything must look and move like the real thing
* Target: **realistic, not cartoon**. This covers places, props, characters, movement, light, weather and sound.
* Nothing is drawn or animated from imagination. First collect real photos or video of that exact thing.
* Put the render and the real reference side by side and compare: shape, size, material, texture, light,
  shadow, weight, speed and timing. Check video frame by frame, not only one still.
* Sizes are true to life (a padlock is small in his hand, a door is taller than he is).
* If something cannot be made realistic yet, say so before showing it.

## 2. Critic loop (before anything is shown)
1. Make a fast, low-resolution test.
2. Act as a strict director and viewer. Compare with the real references.
3. Score each part out of 10: look, proportions, light, posture, movement, expression, consistency.
   Write down what is wrong next to every score. A score without named faults is not a review.
4. Fix the faults, render again, review again.
5. Repeat until every part is 9 or higher. If it is still lower after 3 rounds, stop, show it and say what is weak.
   Never raise a score to finish.

Hooks and scripts get the same loop, judged as a viewer. They are based on research, not made up,
and the hook is about the same thing as the video.

## 3. Sable (main character, same in every video)
* Only his clothes and scarf may change. Body and legs stay as the approved sheet
  (`images/character/Sable body check.png`, first column). No design change without asking.
* Male, "sigma" bearing. Never feminine: no cocked hip, tilted head, knees together or fingers spread by the face.
* Feelings show in the eyes and brows. The mouth opens only when he talks. No glasses.
* Legs straight and plain. Arms rest and move as a real person's do, never bent like a ghost's.
* No border or stroke line where arms and hands join the body, also while moving.
* Never show the back of his head.
* Posture is stable and upright, not too much bending.
* The scarf needs real cloth physics (speed, direction, wind, jumps, falls). **Not built yet.** Build it when asked.

## 4. New postures and movements
* Study how real people do it first (about 100 references for a new posture).
* Use real human motion recordings where possible. Check joints and balance (`bones.py`).
* Compare the result with the real action before it goes into a video.

## 5. Scenes and camera
* Every video gets new places.
* Background people make the scene feel real but never pull attention from Sable.
* Calm camera. Few zoom-ins. Nothing that makes the viewer dizzy.

## 6. Way of working
* Do only the step that was asked. When asked to improve a scene, improve that one, do not replace it.
* Test fast at low resolution and frame rate. Full quality only after Mugdho approves.
* Render on Kaggle (through his PC). Work fast and save his usage limit.
* Finished videos go in `stickman/new-youtube-channel/videos/video-N/`.

## Where things stand
| part | state |
|---|---|
| Sable drawing, eyes, poses, moves | made; drawn in flat line style |
| Background people, 54 props | made; **look cartoon, not realistic**. Kept as base and size reference |
| Three example places | kept as examples only |
| Realistic look for people and props | **not started** |
| How realistic Sable himself becomes | **not decided**. Show a test and ask before changing him |
| Scarf physics, zombies, guards and prisoners | not made |

## Breakwit brand pictures

The channel is **Breakwit**. The banner and logo are made in real 3D (Blender's Cycles, `pip install bpy`), with Sable's own drawing put in after:

- `world3d.py` builds and renders the prison (stone, bars, chains, zombies, light). `python world3d.py banner|logo OUT.png SCALE SAMPLES ASSETS_DIR`; test at scale .5, final at 1.
- `art.py` rounds and lights Sable without moving his lines. Use it for every still of him.
- `brand.py` puts him in: `python3 -m stickman.sable.brand assets DIR`, then render, then `... banner DIR` or `... logo DIR`.
- No orange. His scarf is red. On the banner everything important stays inside x 507-2053, y 508-931, which is all a phone shows.
