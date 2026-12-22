# Rendering in a private workspace

Use a persistent project directory with Python 3.12, FFmpeg with libx264 and libass, ffprobe, and OpenGL via EGL (Mesa software rendering works on Linux). A chat that cannot run commands can still write the shot plan. Rendering needs a local or cloud runner. This package does not provision servers or call an AI service.

Run these commands from the root in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -m frameforge example.json --draft --output preview.mp4
python -m frameforge example.json --only case
python -m frameforge example.json --output finished.mp4
```

The silent example opens a case and reverses the same take. Draft width is 270 pixels including export. See ASSISTANTS.md for review and hardware diagnostics. The second command renders the production take on its own. The last command reuses it and encodes the edit. Keep .shot-cache/ on private persistent storage or use --cache PATH consistently. A fresh ephemeral runner loses the cache. No chat quota savings are guaranteed.

## Make a film

1. Write the narration and mark the visible cause, action and reaction of each line. Follow DIRECTION.md. Use one stable ID for each take. Put the camera and action in a Python module following cue_demo.py. The function scene(t, **args) receives seconds measured from the start of the take. Use only trusted modules.
2. Copy example.json. Set integer fps and a width divisible by 18. List all shared inputs in dependencies and take-specific inputs in each shot's dependencies, including imported helpers, shaders, textures and data. The runner hashes its own file, the scene module, ordinary local imports, core shaders, settings and declared files. Undeclared imports can leave stale frames. Changing a shared input invalidates every dependent shot.
3. Use edit rows to choose a take by id. Optional start is inclusive and stop is exclusive, both in source frames. Optional frames sets the duration in output frames. For example, {"id":"case","start":0,"stop":30,"frames":40,"reverse":true} returns from the last selected frame to the first. Reverse playback eases in and out and rejects peak speeds above 1.85×. Show the trigger before the replay and the changed outcome after it. Use Edit.audio on isolated effects with a sample rate divisible by fps. Keep speech and music moving forward.
4. Optional project keys words and mix point to a JSON file of [start_seconds,end_seconds,"word"] rows and a soundtrack already timed to the final cut. Set accent to a list of uppercase words to highlight. Adjust cues and sound when changing edit lengths. These changes and new trims only require reassembly. The final vertical output is scaled to 1080 × 1920.
5. Review motion and sound in context, including a separate critique. Run python check.py for regression tests. Back up clean takes before clearing old cache entries.

For an existing collection of clean files, use python -m frameforge.editor.editorial manifest.json output.mp4 with clips instead of shots and edit. Each clip needs path, start, stop and frames, plus optional reverse. Supply width, height and fps matching the sources. This route skips the renderer entirely.

## Reusable details

Use crystal.fracture with the glass transform, the same radius and seed throughout. Increase level as damage accumulates. Use crystal.slivers with elapsed seconds from impact and a floor height. For a grasp, animate the open_hand mapping on the actor with side keys -1 and 1. In streets.city, set signal to 0 for red, 1 for amber or 2 for green. Check the signal against the vehicle's path.

## Fast motion test

`python -m frameforge.pipeline.fast module:function START END --output test.mp4` draws a film function on every processor core at 480x270 and 10 fps. Use it to judge movement, camera and timing before any full render. Add `--audio mix.wav` for sound, and `--full` for final picture quality. `FRAMEFORGE_DRAFT=1` turns on the same draft picture for any other script. Always make the final render without it.
