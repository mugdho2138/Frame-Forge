# FrameForge assistant guide

Start with [README.md](README.md), [docs/ASSISTANTS.md](docs/ASSISTANTS.md), [docs/REALISM.md](docs/REALISM.md) and [docs/DIRECTION.md](docs/DIRECTION.md).

- **House style:** new Voxfinch films use the block-cinema kit in [docs/BLOCK_CINEMA.md](docs/BLOCK_CINEMA.md): block world, natural trees, detailed people, real props, flowing camera. Read it first and reuse it.
- **Real-object rule:** look up every object the audience looks at, add it to `frameforge/physics/reference.py`, build its real mechanism and compare it with `python -m frameforge.quality.compare` before filming.
- Keep private productions, scripts, voice tracks, credentials, renders and caches outside the public repository. The only exception is a film its owner asked to publish: it lives in `films/<name>/` with its own rights note. Keep one shared engine.
- Engine fixes, critiques and planning are text-only unless a requested deliverable needs rendering. For long-form edits follow the approved-plan workflow in docs/STORY_DIRECTION.md. Preserve approved lines and duration. Start with the smallest visual fix and report the affected shot IDs. Keep long-form phrase captions separate from Shorts.
- For new story films, follow [docs/STORY_DIRECTION.md](docs/STORY_DIRECTION.md) before writing scene code. Lock narration, map every event to timecoded visible action, direct a distinct hook and payoff, and validate a private story plan against the render manifest. Review the actual draft at normal speed before full-quality rendering.
- Research real objects, physical behavior and set dimensions. Use consistent metric scale, characters, prop states and weather. For every narrated beat show setup, cause, action and reaction.
- Use the frameforge package. Renderer/shaders are in core; character models and performances in characters; sets in environment; motion and physical checks in physics; camera checks in cinema; editing in editor; validation in quality; the runner in pipeline. Follow examples/cue_demo.py and examples/firefly.py within the package.
- Use `python -m frameforge` and docs/PRODUCTION.md. Add real measured markers to new shots, run preflight, inspect actual review sheets and watch the edit at normal speed. Rerender only affected shots. Keep caches and seed stable. Distinguish automated checks, AI review and actual human review. Report unresolved issues.
- For authorized engine updates, sync main, test, review the diff, commit only shared changes and run publish.py or the authorized GitHub connector. Verify the remote commit. Never force push.
- For realistic films follow the low-usage recipe in [docs/CINEMATIC.md](docs/CINEMATIC.md). Reuse cinema/kit.py and existing assets. Deliver at the default full quality; --fast and --draft are previews only.
