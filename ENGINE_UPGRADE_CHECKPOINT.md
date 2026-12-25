# FrameForge engine upgrade: checkpoint (26 Dec 2026)

Owner, 26 Dec: no more demo films. The next pictures are those of a real film. Lightweight tests only. Do not repeat movement tests.
All work is on the local branch `engine-upgrade` (NOT pushed) and in frameforge-engine-upgrade.patch (apply on feba926: `git apply --binary`).

## Status
| Phase | State | Evidence | Missing |
|---|---|---|---|
| 1 Director | complete | director.py, DIRECTOR.md; draft, check, fix, film | taste: a person judges the story |
| 2 Continuity | complete as a check | Plan.state(): place, clothes, props, hands, hour | film modules must read it (step 4 of DIRECTOR.md) |
| 3 Acting and hands | partial | contact.py: drawn palm within 2 mm of the thing, two hands, Grip; critic: frozen listener, loose grip | run speeding up and slowing down, left-over knee pops (up to 6 cm), not yet seen in a finished film |
| 4 Critic | complete | 53 planted faults, all named; own corrections redraw only the shot concerned; preview and produce refuse a faulty PLAN | |
| 5 Integrated film | partial | plan of Kanabhula 2: film2_plan.py, 21 shots, 136.7 s, no fault left | film2.py, voices, animatic, 5 to 10 s final sample |
| 6 Speed | partial | people lit 39x faster; animatic 100 s a minute | Kaggle GPU time NOT MEASURED: notebook still queued 26 Dec |

## Next step (one)
Owner says yes to the changes of Kanabhula 2 listed below, then: film2.py in the manner of film1.py with PLAN = "film2_plan.json" and P.camera(T), P.state(T); HANDS(T); voices; animatic; one approval; Kaggle.
Changes against the sheet: first picture 1.6 s shorter and the helper's first line over it (from 1.2 s); Sajib walks where he used to jump (road twice, palms twice, footprints twice); the camera goes beside him without stopping at every picture; footprint close-up .9 s shorter so his face comes sooner; grandmother scene stands still.

## Earlier notes

Base: branch `places`, commit feba926. Work: local branch `engine-upgrade`, commits e866898, bd5d3fd, 7528769 and the one after it (frameforge-engine-upgrade.patch). NOT pushed.
The fridge film (A_Fridge_Final.mp4) and its code are on no GitHub branch, so it was not audited. The test case is Kanabhula 1.

## Found (with place in the code)
- The long film draws with stickman/cinema/world.py + rig.py, not stickman/render.py. 24-frame pieces, 12 poses a second and `mod.world` do not apply to it.
- rig.compose(): two blurs over the whole 2407x2500 canvas for every layer; a person fills about 10%. 1.5 to 3.2 s for each new drawing = 90 to 95% of the cost of a person. Cairo itself is about 0.05 s, so baking body parts was not needed.
- New drawings a frame: walk 1.0, quarrel 0.57, meal 0.27, night 0.17, stall 0.07.
- Final frame = 12 full passes (Film.many), scene, reflection, AO, fog, focus each time. Cost on the T4: NOT MEASURED YET.
- world.Film.kept.clear() never freed card memory; pictures made anew each frame piled up.
- film1.shots() reused finished pieces by file name only (stale after an edit).
- body.stroll / body.walk: standing foot slides 8 to 10 cm, shin stretched 2.4 cm.

## Done and measured (2 cores, software OpenGL)
| | before | after |
|---|---|---|
| People, 15 real drawings, 1 thread | 18.3 s | 0.47 s (39x), max difference 1 of 255 levels |
| Preview, 1 minute of film | about 40 min (owner) ; 1.0 to 3.6 s a frame measured | 100 s (640x360, 15 fps, sound, captions) |
| Standing foot in a walk | slides 8 to 10 cm | passes the 1 cm limit at 30 and 60 fps |
Tests: tests/test_cinema.py and tests/test_stickman.py (35) pass. Broken examples that must fail: long bone, backward knee, pop, slide, foot in the ground, thing moving before or after the hand, loose grip, face jump, early caption.

Second session: turning, sitting, standing, stairs, door and phone with grip, gliding faces (perform.py, faces.py, suite.py): every joint of every frame passes at 30 and 60 fps. produce.py: overlapped pipeline is pixel-identical to drawing one by one (6 windows, difference 0); killed renders resume; damaged pieces are redrawn; an unchanged film is only re-captioned. test_cinema.py now 20 tests.

## Decided by the owner, 25 Dec, 23:44
The calculated walk, run, turn, sitting and stairs are turned down. Old walk and run stay. Sitting, turning and stairs now come from recordings of people (CMU 14_32, 36_02, 14_21); he then asked for more than 9 of 10 for each; new recordings chosen (walk_free, run_free, turn_back, stairs_up, walk_sit_stand), waiting for his look at real-motion.mp4. No opinion yet on hands, door, phone and faces.

## Open
1. READ THE KAGGLE RESULT: private notebook kaggle.com/code/mdrobiulauwalmugdho/notebook6eb4551072, version 1 (T4 x2; still queued on 25 Dec, 23:30). GPU time per pass, then 120 hard frames new and old. Goal: per_frame <= 1.33, better <= 1.0. It holds the code of the first session, so produce.py on two cards is NOT measured.
2. If the goal is missed: work on what `stages` names as largest. Untested candidates: keep shadows of still things between frames; draw only grass in sight; develop on the card.
3. NVENC against x264, one against two cards: need Kaggle.
4. Two-handed carrying, lifting from the floor, uneven ground for gait.go (footprints handle it for slow steps), and character collision checks are not built.
5. Film 1, 31.2 to 31.5 s: two captions lie over each other. Approved film, so only reported. New captions need no new pictures.
6. The real sound recordings (sfx) are not on GitHub; the animatic uses made ones.

## Commands (in films/kanabhula/code, PYTHONPATH = the repository)
- Animatic: `python film1_sound.py DIR && python -m stickman.cinema.preview film1 out.mp4 --sound DIR/sound.wav`; play and drag: `... preview film1 view`
- Movement: `python -m stickman.cinema.suite check`; clip: `python -m stickman.cinema.preview stickman.cinema.suite out.mp4 --fps 30 --height 480`
- Tests: `python -m unittest tests.test_cinema tests.test_stickman`
- Final, only after approval, on Kaggle from the repository: `bash stickman/cinema/kaggle.sh films/kanabhula/code film1 1920x1080 30`

## Next step of the long film
Film 2 (scenes 5 to 8, sheet2.py): write its F1 list like film1.py, use body.stroll / body.jog and recorded clips for all movement, not gait.go, animatic first, then one approval, then Kaggle.
The first two minutes stay as they are.
