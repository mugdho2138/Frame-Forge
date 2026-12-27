# Breakwit

The English YouTube channel: stickman Shorts in a real 3D world, one narrator, one person, one camera that never cuts. All kinds of videos for this channel, whichever character they use, share one row of numbers.

```
breakwit/
  engine/            shared by every video: light tracer, car, river, trees, hair, ink people
  run.sh             runs a script of one video with the engine
  new-video.sh       makes the folder of the next video
  videos/
    video-1/         Don't Grab Your Phone
    video-2/         the next one, then video-3 ... video-100
```

## Every new video

1. `./new-video.sh "Title"` makes `videos/video-N` with the next free number. Never put a new video in an old number and never save it anywhere else.
2. Each video folder holds everything of that video: `script.md`, `youtube.md` (title by the rules of `TITLES.md`, description, tags, researched on the day), `images/` (render sheet, frames), `code/` (with `code/audio/`), `video/` (finished film).
3. Anything two videos need goes to `engine/`, not into a second copy.
4. Files over 100 MB are refused by GitHub. Keep the full master on the computer and put a copy under 95 MB in `video/`.

## Order of work

1. Script, approved by the owner. After that, not one word changes.
2. Render sheet, approved.
3. **The whole film small and fast** (270x480), so the movement can be judged. Fix here.
4. Full HD once, only after a yes.

## What the owner has already asked for

Check these before showing anything.

- No cuts. A camera move is one turn with one speed curve; it never stops halfway or comes back.
- A phone is seen from his side, in his hand, in front of the wheel.
- The whole body is always there. Under clear water it is seen through the water, not cut at the surface.
- Things happen as in life: he leaves the window above the water, falls in, and only then is he under water.
- Swimming is a real breaststroke: pull, tuck, kick, glide.
- Never the back of a head. Arms move as real arms do.
- Captions sit in one place, same size, low in the picture.
- Voice from ElevenLabs. Sounds free of copyright (CC0), quieter than the voice.

## Run it

Linux with Python 3, `pip install numpy scipy opencv-python cairocffi pyoidn`, ffmpeg, gcc and [Embree 4.4](https://github.com/RenderKit/embree/releases) unpacked. Install the fonts of the FrameForge `fonts` folder for the captions.

```
export EMBREE=/path/to/embree
./run.sh 1 movie.py main 830 831 1 270 480 270 480 1 /tmp/look      # one small picture
```

`movie.py SET first last step W H trace-W trace-H samples OUTDIR`
