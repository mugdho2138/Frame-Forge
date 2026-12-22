# Story direction: script to screen

The director's job is not to illustrate words with a moving camera. It is to make the audience understand a sequence of events, choices and consequences. Keep the existing voxel character style; direct the surrounding world as a believable film.

For vertical stories, see [Shorts direction and physical review](SHORTS.md) for optional checks on physical, mythical and absurd story rules.

## 1. Lock the story before building scenes

- Read the complete script. Identify the question the audience will ask, what the character wants, the obstacle, the turning point and the answer. Flag unclear wording and causal gaps rather than inventing contradictory scenes.
- Use the actual voice track's timings when available (including pauses); do not squeeze action into an arbitrary runtime. First simplify the staging, trim redundant coverage or move the camera earlier. If the approved dialogue or runtime must change, flag the exact conflict for the author.
- Split every line into **visible events**, not just a location. "He opened the box and found a broken watch" needs the opening, the reveal, the fracture and his reaction. A shot of him already holding the watch is insufficient.
- Make the first image meaningful before the voice explains it. Use distinct staging for the hook and the main setup. A flash-forward can show the consequence first, followed by a clearly signaled return to the beginning. A continuous opening is acceptable if motivated.
- Plan escalating information, emotion or stakes. Change location when the action requires it; vary scale, composition and perspective within a location. Do not confuse more rendered frames with more narrative beats.

### Approved plans and local repairs

Before approval, tell the story back in three sentences. Who wants what? What choice changes the outcome? What visible consequence answers the opening question? If removing a shot changes none of those answers, explain its emotional purpose or consider trimming it. Do not add exposition to cover unclear staging.

For long-form projects add `"format": "longform"` and `"require_approval": true` to the private plan. In each important sequence map the actual event IDs in the top-level `beats` list, for example `[{"id":"gate","cause":"heard_knock","action":"opened_gate","reaction":"recognized_child"}]`. Give a silent reaction its own evidence window and a timing_reason if it follows speech. Avoid character cards over dialogue or during a reveal. Use a close shot of the hand when contact matters, then stay on the person whose decision changes. Name what motivates each camera move.

Only after the author approves, run `python -m frameforge.cinema.story plan.json --freeze` once. Keep plan.approved.json beside plan.json. For subsequent changes run `python -m frameforge.cinema.story plan.json`. This compares dialogue, speaker IDs, timing, runtime, story question, resolution and beat order against the snapshot. It reports changed cut IDs. Check adjoining eyelines and prop states. For an approved rewrite, preserve the original and give the new plan a separate filename. A snapshot is a workflow check, not access control. Standalone film scripts bypass this check unless they call check_file before production.

For long-form subtitles, use measured speech cues with natural phrase breaks. Optionally put `"captions": [{"start":0,"stop":32,"text":"The street vanished"},{"start":32,"stop":60,"text":"under water."}]` on the matching cue in the example plan. Times are absolute output frames, stop exclusive. Use `python -m frameforge.cinema.story plan.json --srt dialogue.srt` to write a separate track. Fix warnings at measured pauses. Never accelerate speech to fit the captions. Caption changes alone can use the existing clean footage.

These commands never render. They check declarations only. When video production is requested, inspect real motion and audio separately.

## 2. Direct each scene, then each cut

Use [the sample plan](examples/story-plan.json), a synthetic twelve-second planning fixture, as a schema. Save the real plan in the private project.

| Dramatic job | Suggested visual grammar |
| --- | --- |
| Hook | Visually legible question or consequence, immediate subject and stakes |
| Setup | Establish geography and who is present; reveal the normal world |
| Cause | Insert of the triggering action or environmental change |
| Escalation | Show the consequence and the character's response, with scale |
| Choice | Eyeline, over-the-shoulder or reaction; reveal the alternative |
| Action | Show the action in space with clear start, contact and completion |
| Payoff | Resolve the hook; show what changed |

These are options, not a mandatory seven-cut template. Cut to new information, motivated movement, a gaze or a sound bridge. Keep the screen direction, eyelines, entrances, exits and spatial relationships intelligible. Use establishing views again when geography changes. Give complex movement or an emotional reaction space to breathe; test holds at normal playback speed.

## 3. Research the real action and environment

For each scene, list the physical or cultural facts that affect the shot. Consult authoritative references and real footage or diagrams; capture the URL, observation and specific visual implementation in the plan. Research only unfamiliar/high-impact subjects, reuse verified asset references, and do not spend time rereading generic engine source.

- Flood: distinguish rainfall, surface runoff and rising water; show terrain, gravity, depth, debris contact and a coherent waterline.
- Hurricane: establish wind direction, rain, vegetation motion, scale and the relevant hazard (wind, rainfall or storm surge). Do not imply that every hurricane produces identical conditions.
- Sun: match distance, apparent scale, exposure, lighting direction and the type of solar feature actually being depicted.
- Mythical powers: define what triggers the power, how it affects matter and light, its limits and its consequences. Keep the invented rule consistent with realistic interactions unless the script explicitly changes it.

The research record is evidence of what the director used, not automated proof of accuracy. Review actual images against sources. Respect asset licenses.

## 4. Preflight: keep the plan and edit in sync

The JSON uses half-open output frame ranges: start inclusive, stop exclusive. Each narration cue has a unique ID, text, timing and one or more observable events. Each cut has a separate ID, a source take, exact range, location, scene, camera, action and dramatic purpose. Map every event to a visible frame interval inside one or more shots. Deliberate audio leads/lags require a timing reason. Specify actual source trim/reverse when applicable.

Declare continuity keys appropriate to your story: character positions, clothing, prop ownership and damage, story time, weather, lighting, physical state. Track entry and exit snapshots. Changes *within* a shot must be visibly enacted. A change across cuts requires a transition reason, visible connection and explicit changed keys. A transition is not permission to teleport an object.

Run the lightweight planner before writing or rendering geometry:

```sh
python -m frameforge.cinema.story /path/to/story-plan.json
```

When the render manifest exists, add a path relative to that manifest:

```json
"story_plan": "story-plan.json"
```

```sh
python -m frameforge.cinema.story /path/to/story-plan.json --manifest /path/to/project.json
python -m frameforge /path/to/project.json --story-check
```

The preflight rejects incomplete script coverage, unmapped events, timeline gaps, unexplained state changes, missing research notes, indistinct hook staging without justification and divergent edit trims/order/durations/reverse. It reports repeated dramatic purpose or long holds for review. Legacy manifests without a plan remain supported; new story productions should supply one. It cannot judge whether the chosen camera or storyboard actually tells the story.

## 5. Approve the animatic, not the expensive render

1. When a video or motion test is requested, render the low-resolution draft with narration and captions: `python -m frameforge project.json --draft --review --output animatic.mp4`. Use placeholder geometry for unknown sets first if needed. Keep exact timing; use fast mode only for additional preview, not final review.
2. Read the **actual** encoded edit's review sheets. Inspect each event at its mapped output time, including before/after contact, reveal and transitions; extract extra frames where needed. Watch the entire animatic at normal speed. Ask an uninformed reviewer to explain the story without reading the script; unclear cause/action means revise.
3. Review in separate passes: story (missing/misleading events, hook and payoff), cinema (geography, pacing, staging, silhouettes, motion), realism (scale, support/contact, weather, mechanics), continuity (props, wardrobe, direction, time), editorial (voice, captions, cut rhythm). Silence the voice once to check the visual story. Fix the earliest underlying problem, not each symptom.
4. Only after the cut is understandable, refine materials, set dressing, lights and animation. Render changed takes using the existing cache. Watch the finished encoded movie and inspect problem frames. Do not call structural checks a human or visual review. Record unresolved failures and do not mark the result ready if major story events are missing.

After publishing, compare the first seconds, dips and replay spikes in actual audience retention with the shot plan. A high replay count can signal confusion, not just excitement. Use this feedback for the next film; no editing pattern guarantees virality.

## Research behind the workflow

- [Walt Disney Animation Studios — Story](https://www.disneyanimation.com/process/story/) and [Layout](https://www.disneyanimation.com/process/layout/): develop boards, timing and emotion, then stage and edit the film in rough 3D before final animation.
- [Pixar in a Box — The art of storytelling](https://www.khanacademy.org/partner-content/pixar/before-the-story/storytelling): story structure, characters and the language of film.
- [YouTube — Shorts deep dive with Jenny Hoyos](https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/): strong immediate hooks and concise mini-stories.
- [StudioBinder — Eyeline match](https://www.studiobinder.com/blog/what-is-an-eyeline-match/): link shots through gaze and coherent screen geography.
- [IndieAnimation discussion](https://www.reddit.com/r/IndieAnimation/comments/1u03adr/things_to_know_before_starting_a_short_film/): practitioner perspective on animatic-first production; anecdotal, not a universal rule.
- [YouTube audience retention](https://support.google.com/youtube/answer/9314415): use real viewing data to check pacing and confusing moments.
- [NWS hurricane hazards](https://www.weather.gov/wrn/hurricane-hazards), [NWS flood information](https://www.weather.gov/safety/flood) and [NASA Sun facts](https://science.nasa.gov/sun/facts/): examples of subject-specific reality references.
