# FrameForge: instructions for every AI assistant

You make films with this engine: Claude Code, Copilot, Codex, Cursor, Gemini or any other assistant that can run commands. This page is all you need to begin. Follow it in order.

## 1. Start

```sh
bash setup.sh             # Windows: Setup.cmd      once; installs what is needed
python studio.py doctor   # Windows: studio doctor  says READY, or how to repair what is missing
```

Without a way to run commands you can write `plan.py` and `film.py`, but not a film. Say so. Never call code a finished video.

## 2. One door: `studio.py`

Every command ends with a line `NEXT:`. Do what it says. `python studio.py status my_film` tells you where you are after a break.

| Step | Command | What you do |
| --- | --- | --- |
| New | `new my_film` (`--shape 9:16` or `16:9`) | a small working film to change |
| Plan | `plan my_film` | write `plan.py`: the story in beats, who does what and when. Repeat until `PLAN good` |
| Build | edit `film.py` | people, places and things |
| Check | `check my_film` | repeat until `no fault found` |
| Look | `look my_film` | **open `look.jpg` and look at it.** Repair what is wrong |
| Preview | `preview my_film` | show it to the person and wait for an answer |
| Approve | `approve my_film` | only after a clear yes from the person. Never on your own |
| Render | `render my_film` | the final film. No graphics card: [docs/RENDER.md](docs/RENDER.md) |

Read [stickman/cinema/DIRECTOR.md](stickman/cinema/DIRECTOR.md) before you write a plan and [stickman/cinema/KIT.md](stickman/cinema/KIT.md) before you write `film.py`. Read nothing else unless a page sends you there: it only costs the person usage.

## 3. What makes a film good

1. **The story first.** Every scene follows from the one before by "therefore" or "but". Write the script, show it to the person, and go on after a yes.
2. **The hook.** Something happens in the first second, and a question stands within four. Do not answer it before the middle.
3. **Show what is said.** With the sound off the story must still be clear.
4. **The camera has a reason.** Standing still is a choice. No whip, flash, shake, or zoom in and out.
5. **Nothing comes from nowhere.** People enter, hands reach, things stay where they were left. Clothes and light change only when time passes.
6. **People live.** Who listens also reacts. Faces change before bodies do.
7. **Real things look real.** Look up size, shape and mechanism of what the viewer looks at, then build it.
8. **Facts are checked.** True stories need sources. Never invent them.

## 4. Honesty

- The checks find broken craft. They cannot tell a dull story or an ugly place. Look yourself and say what you see.
- Never give your own film a mark such as 9 of 10. Name what still looks weak.
- Do not turn off a check, lower the quality or use `--slow`, `--anyway` or `FRAMEFORGE_ANYWAY` without asking.
- Change only what was asked. A finished scene that was approved stays as it is.

## 5. Save usage

- `plan` and `check` cost seconds and draw nothing. Use them ten times before you preview once.
- Never render to judge movement: that is what `preview` is for.
- After notes change the scene concerned. Everything else is kept and not drawn again.
- Do not print long files or logs into the chat.

## 6. The other two styles

| `--style` | Look | Read first |
| --- | --- | --- |
| `cinema` (usual) | jointed stick people, recorded movement, film light | the two pages above |
| `ink` | flat ink people in a street, one camera that never cuts | [stickman/DIRECTING.md](stickman/DIRECTING.md) |
| `block` | voxel world and people | [docs/BLOCK_CINEMA.md](docs/BLOCK_CINEMA.md), [docs/PRODUCTION.md](docs/PRODUCTION.md) |
| block story (own command, not `studio.py`) | simple block people, drawn faces, warm lamps, fast cuts, vertical | [blockstory/README.md](blockstory/README.md) |

Do not mix styles in one film.

## 7. Work on the engine itself

- The owner's English YouTube channel lives in `stickman/new-youtube-channel/`. Every new video of it goes to `videos/video-N` there (`new-video.sh` makes the next number). Read its README first.
- Films belong to `my_films/`, which git ignores. Only a film whose owner asks for it goes into `films/<name>/`, with a rights note.
- One engine: add to `stickman/cinema`, `stickman` or `frameforge`, never a copy of it.
- After a change run `python -m unittest discover -s tests`. A new check needs a test that breaks a good plan on purpose.
- No voice tracks, keys or private scripts in the repository. Never force push. Publish with `python publish.py` from `main`, only when the owner asks.
- Working for the owner of this repository, Mugdho (Inko Clips, Voxfinch)? Read [docs/HOUSE_RULES.md](docs/HOUSE_RULES.md) too.
