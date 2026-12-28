# Video 1: Don't Grab Your Phone

A car falls into a river, and the phone is the wrong thing to grab. 57.2 seconds, 1080x1920, 30 fps, 174 words. Status: finished 28 December 2026, not yet uploaded.

![Fifteen frames of the film](images/frames.jpg)

- `video/dont-grab-your-phone.mp4`: the finished film, 81 MB copy (the 150 MB master is on the owner's computer)
- `images/thumbnail.jpg`: the thumbnail, 1080x1920
- `youtube.md`: title, description and tags
- `script.md`: the script with times, `images/render-sheet.jpg`: the approved plan
- `code/shots_main.py`: what happens and where the camera is, `set_main.py`, `set_bath.py`, `set_pedal.py`: the places, `movie.py`: renders, `join.py`: puts the parts together with captions, `sound.py`: the mix

## Voice and sounds

Voice from ElevenLabs. It was made on the free plan, which has no commercial licence: make it again on a paid plan before the video earns money. The numbers of the sound files are their Freesound ids (CC0).

## Render again

From `breakwit`, with `/tmp/F` as the work folder. Each line can be split over several computers by its first and last frame.

```
Q="1 1080 1920 630 1120 3"
./run.sh 1 movie.py main 0 1690 $Q /tmp/F/main
ALT=1 ./run.sh 1 movie.py main 96 144 $Q /tmp/F/main_alt
./run.sh 1 movie.py pedal 195 301 $Q /tmp/F/pedal
./run.sh 1 movie.py bath 870 933 $Q /tmp/F/bath
./run.sh 1 hook.py 91 170 1
./run.sh 1 hq2.py
./run.sh 1 sound.py
NF=1716 ./run.sh 1 join.py /tmp/F /tmp/film.mp4
```

Frames are counted before the pause that was added at 3 seconds: film frame 170 and later is source frame minus 27 (`hook.py`). About 8 seconds a frame on 2 cores.
