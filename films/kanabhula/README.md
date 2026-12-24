# কানাভুলা

The first long film of Inko Clips, in work. Made with the [cinema people](../../stickman/cinema/README.md).

`code/cast.py` holds the people, `code/sheets.py` draws the character sheets, `code/move_test.py` the small film that shows how they move.

Everything here belongs to its owner.

## First minute

`python shots.py` (add `--small` for a quick look) makes the 15 pictures in `images/minute-1`, `python minute.py` the render sheet: three pages of shots and one page with the time, weather and fog of every scene. Times are estimates until the voice is recorded.

`python move1.py out.mp4 15` makes the whole minute as a small film to judge movement (`grid out.png 3 12.5 40` shows single moments). `stickman/cinema/body.py` holds the upright body that stands, sits, turns and reaches under a camera that may go all the way round.

## The whole film as pictures

`python opening.py` and `python opening_sheet.py` make shots 1 to 15 of the final script, `python rest.py [16 17 ...]` and `python rest_sheet.py` shots 16 to 76 and `images/kanabhula-render-sheet.pdf`. `figs.py` holds bodies on the ground, embraces and things in a hand.

`python move2.py run out.mp4 15` is the first minute as a small film, `move2_check.py` follows every head, hand and foot through it, `move2_sound.py out.wav` makes its sound (no voices yet).
