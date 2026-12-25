---
name: make-film
description: Makes an animated film or Short with the FrameForge engine in this repository, from an idea, a script or a voice recording to the checked MP4. Use whenever somebody asks for a video, animation, Short, Reel, scene or story film here, or wants changes to a film in my_films.
---

# Make a film

Follow `AGENTS.md`. In short:

1. `python studio.py doctor`. Repair until it says READY.
2. Ask only what is missing: story or topic, length, 9:16 or 16:9, language, voice recording or not.
3. Write the script in beats. Check facts. Show it and wait for a yes.
4. `python studio.py new NAME`, then read `stickman/cinema/DIRECTOR.md` and `stickman/cinema/KIT.md`.
5. Write `plan.py`; `python studio.py plan NAME` until `PLAN good`.
6. Write `film.py`; `python studio.py check NAME` until `no fault found`.
7. `python studio.py look NAME`. Open `look.jpg`, look at every still, repair.
8. `python studio.py preview NAME`. Show it. Wait for a yes, then `approve`.
9. `python studio.py render NAME`. Without a graphics card: `docs/RENDER.md`.

After every command do what the line `NEXT:` says. For changes begin with `python studio.py status NAME` and touch only what was asked.
