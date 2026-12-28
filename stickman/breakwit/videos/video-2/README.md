# Video 2: He Broke Back Into Prison

A man leaves prison after 14 years for killing his wife, sees her alive, and breaks back in. Fiction. 54.7 seconds, 1080x1920, 30 fps. **Status: finished 28 December 2026.** Scheduled on YouTube for 30 December 2026, 2:00 PM Bangladesh time.

- `script.md`: the script with times
- `animation-plan.md`: scenes, camera, the owner's complaints and what is still open
- `images/`: character sheet, places, the 14 key shots
- `video/broke-back-into-prison.mp4`: the finished film, 73 MB copy (the 127 MB master is on the owner's computer). `version-1-not-approved.mp4` and `version-2-small.mp4` are older states
- `youtube.md`: title, description, tags and settings
- `images/thumbnail-4.jpg`: the chosen thumbnail, 1080x1920
- `code/`: everything needed to change and render it

## How it is made

1. `code/sets.py` holds the places in 3D (Blender's Cycles, `bpy`). `film/plates.py` renders them empty at key moments of the camera path, with their depth.
2. `film/film.py` flies the camera between those pictures (`film/warp.c`), draws the people for each frame and adds the captions. For changes in acting, change only this file.
3. `film/sound.py` mixes voice, music and effects into `au/mix.wav`.

After a change of the camera (`film/path.py`) or a place (`sets.py`), render the sets of that part again.

## Set up

Linux or WSL, Python 3.13, ffmpeg, gcc.

```
pip install numpy scipy opencv-python-headless cairocffi cairosvg pillow bpy==5.3.1
git fetch origin breakwit-sable && git worktree add ../sable origin/breakwit-sable     # from the top folder; Sable's drawing lives there
cd stickman/breakwit/videos/video-2/code
export SABLE=/full/path/to/sable
gcc -O3 -march=native -ffast-math -shared -fPIC film/warp.c -o film/warp.so -lm
```

## Look and render

`film.py SETS WIDTH FPS first last step OUT`, where OUT is an mp4 or a folder for pictures.

```
python3 film/film.py plates-small 540 30 0 1641 1 small.mp4      # whole film, small
python3 film/film.py plates-small 540 30 1128 1129 1 out/look    # one picture: the kiss
python3 film/sound.py
ffmpeg -i small.mp4 -i au/mix.wav -c:v copy -c:a aac -shortest small-sound.mp4
```

## Finish in full HD

`plates-hd` has parts B, C and D. A, E and F are missing. Make them with `python3 carx.py`, then `python3 film/plates.py A,F,E 1.25 48 plates-hd gpu` (leave out `gpu` without a graphics card, it is slow then). After that: `CRF=17 python3 film/film.py plates-hd 1080 30 0 1641 1 big.mp4` and add the sound as above.

## Voice and sounds

The voice was made on ElevenLabs' free plan, which has no commercial licence: make it again on a paid plan before the video earns money. Every other sound in the finished film is CC0, listed in `code/au/cc0/SOURCES.md`. The finished film does not use `heart.mp3`, `music.mp3`, `key.mp3` and `steps.mp3` in `code/au`: the source of the first two was never written down.
