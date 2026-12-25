# Block films with an assistant

For `--style block` only. Every film begins with [AGENTS.md](../AGENTS.md).

Use a trusted, private working copy with command execution. Work in the repo root. Keep the same engine revision, Python environment, seeds, assets and project JSON when switching tools. Require Python 3.12, FFmpeg with libx264 and libass, ffprobe and OpenGL 3.3. On Windows use Setup.cmd once, then replace `python -m frameforge` with `.\Render.cmd` in PowerShell. Linux needs EGL and the pinned packages from requirements.txt. A text-only chat can prepare code but cannot render here.

New Voxfinch films use the house style in [BLOCK_CINEMA.md](BLOCK_CINEMA.md). Copy `frameforge/examples/rain_lane.py` for the structure of a shot.

## Start with a known scene

```sh
python -m frameforge --doctor
python -m frameforge example.json --draft --review --output check.mp4
python -m frameforge lightkeeper.json --draft --only landing
python -m frameforge lightkeeper.json --draft --review --output acting-test.mp4
```

The case checks the forward and reversed edit. The silent Lightkeeper sample uses existing character acting, four shots and the same continuous clock. Inspect the generated review JPEGs with an image viewer and watch transitions at normal speed. With --review the engine decodes every frame and saves three samples per edit. Flat samples are warnings. Review is a separate step from human approval.

## Give the assistant this instruction

> Read ASSISTANTS.md, REALISM.md and DIRECTION.md. Research unfamiliar actions and objects once, record dimensions and physical facts, and attach measured realism contracts to new shots. Use the existing FrameForge renderer and production.py. Preserve the approved characters, lighting, aspect ratio, frame rate and seeds. Change only the shots I specify. Map every narrated beat to visible setup, action and reaction. Use existing performances in firefly.py and cast.py as examples. Give each camera cut its own shot ID. Check contacts, occlusion, camera speed, facial intent, gravity and prop continuity. Run --preflight first, then the draft with --review, inspect the images, then render the approved project without --draft. Return the actual verified MP4 path, any remaining visual issues and the command used. If execution is unavailable, say so. Never report code alone as a finished render.

## Produce a film

Copy lightkeeper.json into your private workspace as story.json. It is an example with authored animation. New stories still need choreography. For an existing project, use its own filename. Keep separate outputs for drafts and delivery.

```sh
python -m frameforge story.json --draft --review --output draft.mp4
python -m frameforge story.json --review --output film.mp4
```

- Use integer offset in source frames to continue scene time across shots. Each module implements scene(t, **args). Attach direction rules as in cue_demo.py. Set width to 1080 for native Full HD or keep your approved project width. Drafts are 270 × 480 and retain timing. Remove --draft for delivery.
- Keep .shot-cache and the finished MP4 on the same persistent workspace. Repeating a command verifies the export hash. Add --only ID to bake just one take. Removing --only uses it in the final edit. Editing narration or words changes the edit, not the clean take. Keep each independently changed shot in its own module to limit invalidation.
- Ordinary local Python imports and core shaders are tracked. Declare dynamic imports, package initializers, external data, textures and other inputs in dependencies. Keep StaticSet immutable and make a new instance if scenery moves. For changes outside tracked files, use a fresh --cache directory. Use --rebuild for an isolated run. Avoid relying on unseeded randomness.
- Doctor reports the actual OpenGL device. On Windows use native graphics drivers. A software renderer can be much slower. On Linux a headless workspace can use Mesa. For graphics issues retry with --sync --rebuild. Set FRAMEFORGE_GL to native or egl only if needed. The GPU path queues two frame buffers. The final encoding remains libx264 with unchanged quality settings. CPU, GPU and encoder differences can affect runtime and compressed bytes.
- Preserve the actual clean takes when switching assistants. For older baked projects with reedit.json, use their included editorial.py instructions. See PRODUCTION.md for cue and edit formats.

For cloud chat runners, retain the project and clean takes in persistent private storage where available. Run lightweight --preflight before GPU/CPU rendering. Use --every-frame on risky shots and open the exported review JPEGs. Use the encoded MP4 for motion review when playback is available. If the chat cannot execute Python/FFmpeg/OpenGL or cannot view the output, report that limitation. Review sheet cache avoids a second full decode for unchanged outputs.
