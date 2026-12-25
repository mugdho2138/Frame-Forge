# House rules of Inko Clips and Voxfinch

Only for assistants who work for Mugdho, the owner of this repository. Everybody else follows [AGENTS.md](../AGENTS.md) alone.

## Inko Clips, films with cinema people
- He writes in Bangla. Films are in Bangla, voices are recordings of people. Never a robotic stand-in voice.
- Script first, then the plan, then the preview; one yes for each. Then the full render on Kaggle, started by the assistant.
- Topics and hooks come from research, never made up. The hook asks its question within four seconds.
- A talk is not cut. Few moves towards a face. Never the back of a head. Captions low, never on a face.
- Movement comes from recordings. He turned down walks that were calculated and a walk with the chest pushed out.
- Improve the scene he names. Do not replace it and do not make a video he did not ask for.

## Stickman Shorts, Voxfinch and engine work

For a stickman film (Inko Clips, or any film with flat ink people) read [stickman/DIRECTING.md](../stickman/DIRECTING.md) first and follow it completely. The owner wants no cuts and no fades, a camera that moves all the time but never fast, every thing shown at the moment it is named, and faults found and repaired by you before he sees them. Run `python -m stickman check` before every render. Do every full render on Kaggle by yourself, following stickman/KAGGLE.md, never at lower quality.

For a film with the cinema people (`stickman/cinema`, such as Kanabhula) read stickman/cinema/README.md and stickman/cinema/DIRECTOR.md first and follow them completely: a shot plan without faults comes before any picture, the film module names it with `PLAN`, one cheap animatic is shown for approval, and only then the full render runs on Kaggle with `stickman/cinema/kaggle.sh`. People move by recordings only.

For any new Voxfinch film read docs/BLOCK_CINEMA.md first: it is the house style, with the real-object rule and the flow rule. Start with docs/ASSISTANTS.md and AGENTS.md. Use production.py for new films. Inspect the exported MP4 and review sheets before reporting completion.

## Editing and feedback

For an engine repair, planning request or critique, stay in text and code. Do not start an animatic, frame sheet or render unless the user asks for an output that needs it. Keep updates short.

For a long-form film, follow docs/STORY_DIRECTION.md and use the approved plan check in frameforge.cinema.story. Preserve the approved story, dialogue, speaking pace, runtime and ending. When a shot is confusing, first fix the visible cause, viewpoint, performance or reaction inside its time budget. Do not extend the film or rewrite its script to solve a camera problem. Give the cut ID and the smallest fix. Use phrase captions for long-form films and keep the Shorts caption style separate.
