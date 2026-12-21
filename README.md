# FrameForge

A portable 3D voxel animation project for Python 3.12, ModernGL and GLSL. Use the same files with any coding assistant that can read and edit a repository. Rendering needs OpenGL 3.3 or a compatible software renderer. A chat that only reads text can plan shots and propose patches. No model API or Blender install is required.

## First preview

Run from the repository root. Windows users can run Setup.cmd. On Linux with Mesa EGL installed, run the following commands.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python preview.py 9.52 11.75 17.21 30.2
python check.py
```

Look in rev/ for the four stills. The check samples all 30 shots and checks for blank or repeated images. Review motion separately.

## Harbor example

The included timeline runs 66 seconds. It defaults to generated music and effects. To restore the original performance locally, copy dialogue.wav and words.json from your Harbor project before rendering. Use 24 kHz mono PCM16 audio and a JSON array of rows like `[1.2,1.6,"Hello","M"]` in seconds. Speaker codes M, B and G drive mouth motion for the mother, boy and guard. N is narration. Audio and captions are local inputs.

Install FFmpeg with libx264, AAC, libass and FFprobe. In your activated environment run the following steps. Full resolution renders may take time.

```sh
python score.py
python render.py 0 30
python assemble.py
python audit.py
```

This creates Three-Flashes-Harbor.mp4 at 1080 × 1920 and 48 fps. To replace only shot 13 run `python render.py 13 14` and repeat assembly and audit. Montserrat is bundled under fonts/OFL.txt.

## Working together

Give any assistant AGENTS.md and your brief. Use a private working copy for new films. The bundled example is authored Python. Changing narration alone will not direct a new film.

Maintainers can run `git pull --ff-only` before editing. Review the staged diff and commit only shared code on main. Run `python publish.py` to test the committed snapshot and push it to the configured origin. To run it automatically after each main commit in a trusted clone, enable the hook with `git config --local core.hooksPath .githooks`. Disable it with `git config --local --unset core.hooksPath`. Requires authenticated write access. A failed check or push leaves the local commit intact. Retry publish.py after resolving the problem. Other users pull updates with `git pull --ff-only`.

## Using this repository with an assistant

Open [Frame-Forge](https://github.com/mugdho2138/Frame-Forge) in a coding workspace with access to this private repository, or clone it with authenticated Git.

```sh
git clone https://github.com/mugdho2138/Frame-Forge.git
cd Frame-Forge
```

Give the assistant this starting prompt.

> Read AGENTS.md and README.md. Use the existing FrameForge engine. Run the preview checks, then plan the shots from my script. Keep episode files private. For engine changes, test and publish only the reviewed code to this repository and verify the commit.

The automatic hook is local to each clone. A chat with no repository access cannot push updates.
